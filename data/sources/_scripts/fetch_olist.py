#!/usr/bin/env python3
"""Build the Olist Brazil review source from a local kagglehub cache.

The script deliberately has no third-party dependencies. It copies the nine
original CSV files byte-for-byte into ``data/sources/olist_brazil/raw``, then
builds a deduplicated review-level table and a review-to-product bridge.

Usage:
    python data/sources/_scripts/fetch_olist.py
    python data/sources/_scripts/fetch_olist.py --from-cache /path/to/versions/2
    python data/sources/_scripts/fetch_olist.py --check

``--check`` is read-only: it validates row counts, keys, joins, PII residuals,
truncation flags, manifest claims, and provenance hashes.
"""

from __future__ import annotations

import argparse
import csv
import hashlib
import json
import os
import re
import shutil
import sys
import tempfile
from collections import Counter, defaultdict
from collections.abc import Iterable, Iterator
from datetime import UTC, datetime
from pathlib import Path

from common import WINDOW_END, WINDOW_START

SOURCE = "olist_brazil"
SOURCE_URL = "https://www.kaggle.com/datasets/olistbr/brazilian-ecommerce"
DATASET_HANDLE = "olistbr/brazilian-ecommerce"
DATASET_VERSION = 2
LICENSE = "CC-BY-NC-SA-4.0"
LICENSE_URL = "https://creativecommons.org/licenses/by-nc-sa/4.0/"
DEFAULT_CACHE = (
    Path.home()
    / ".cache"
    / "kagglehub"
    / "datasets"
    / "olistbr"
    / "brazilian-ecommerce"
    / "versions"
    / "2"
)

OUT = Path(__file__).resolve().parents[1] / SOURCE
RAW_DIR = OUT / "raw"
MAIN_TABLE = "olist_reviews.csv"
MAPPING_TABLE = "olist_review_products.csv"
PROVENANCE = OUT / "provenance.csv"
MANIFEST = OUT / "manifest.json"
README = OUT / "README.md"

RAW_FILES = (
    "olist_customers_dataset.csv",
    "olist_geolocation_dataset.csv",
    "olist_order_items_dataset.csv",
    "olist_order_payments_dataset.csv",
    "olist_order_reviews_dataset.csv",
    "olist_orders_dataset.csv",
    "olist_products_dataset.csv",
    "olist_sellers_dataset.csv",
    "product_category_name_translation.csv",
)

MAX_COMMENT_CHARS = 1000
MAIN_FIELDS = (
    "review_id",
    "order_id",
    "review_score",
    "review_comment_title",
    "review_comment_message",
    "review_creation_date",
    "review_answer_timestamp",
    "customer_state",
    "product_count",
    "product_ids",
    "is_empty_comment",
    "truncated",
    "title_truncated",
    "message_truncated",
    "pii_cleaned",
)
MAPPING_FIELDS = (
    "review_id",
    "order_id",
    "product_id",
    "category",
    "category_pt",
    "category_en",
)
PROVENANCE_FIELDS = (
    "source",
    "url",
    "version",
    "cache_path",
    "raw_file",
    "bytes",
    "sha256",
    "copied_at_utc",
    "note",
)
PII_TYPES = ("email", "phone", "cpf", "cnpj")
PII_MARKERS = {
    "email": "[email-removed]",
    "phone": "[phone-removed]",
    "cpf": "[cpf-removed]",
    "cnpj": "[cnpj-removed]",
}

RE_EMAIL = re.compile(r"(?i)(?<![\w.+-])[\w.+-]+@[\w-]+(?:\.[\w-]+)+")
RE_CPF = re.compile(r"(?<!\d)(?:\d{3}\.\d{3}\.\d{3}-\d{2}|\d{11})(?!\d)")
RE_CNPJ = re.compile(r"(?<!\d)(?:\d{2}\.\d{3}\.\d{3}/\d{4}-\d{2}|\d{14})(?!\d)")
RE_PHONE_BR = re.compile(
    r"(?<!\d)(?:\+?55[\s.-]?)?"
    r"(?:\([1-9]{2}\)|[1-9]{2})[\s.-]?"
    r"(?:9\d{4}|[2-5]\d{3})[\s.-]?\d{4}(?!\d)"
)
RE_PHONE_SERVICE = re.compile(
    r"(?<!\d)(?:0800|3003|4003|4004|4020)[\s.-]?\d{3,4}(?!\d)"
)


class CacheError(RuntimeError):
    """Raised when the requested local Kaggle cache is unusable."""


def utc_now() -> str:
    return datetime.now(UTC).strftime("%Y-%m-%dT%H:%M:%SZ")


def sha256_file(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def atomic_write_bytes(path: Path, body: bytes) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    fd, temporary = tempfile.mkstemp(prefix=f".{path.name}.", suffix=".tmp", dir=path.parent)
    try:
        with os.fdopen(fd, "wb") as handle:
            handle.write(body)
            handle.flush()
            os.fsync(handle.fileno())
        os.replace(temporary, path)
    except BaseException:
        Path(temporary).unlink(missing_ok=True)
        raise


def atomic_write_text(path: Path, text: str) -> None:
    atomic_write_bytes(path, text.encode("utf-8"))


def atomic_write_csv(path: Path, header: Iterable[str], rows: Iterable[Iterable[object]]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    fd, temporary = tempfile.mkstemp(prefix=f".{path.name}.", suffix=".tmp", dir=path.parent)
    try:
        with os.fdopen(fd, "w", encoding="utf-8-sig", newline="") as handle:
            writer = csv.writer(handle, lineterminator="\n")
            writer.writerow(header)
            writer.writerows(rows)
            handle.flush()
            os.fsync(handle.fileno())
        os.replace(temporary, path)
    except BaseException:
        Path(temporary).unlink(missing_ok=True)
        raise


def atomic_copy(source: Path, destination: Path) -> None:
    destination.parent.mkdir(parents=True, exist_ok=True)
    fd, temporary = tempfile.mkstemp(
        prefix=f".{destination.name}.", suffix=".tmp", dir=destination.parent
    )
    try:
        with source.open("rb") as src, os.fdopen(fd, "wb") as dst:
            shutil.copyfileobj(src, dst, length=1024 * 1024)
            dst.flush()
            os.fsync(dst.fileno())
        os.replace(temporary, destination)
    except BaseException:
        Path(temporary).unlink(missing_ok=True)
        raise


def iter_csv(path: Path) -> Iterator[dict[str, str]]:
    with path.open(encoding="utf-8-sig", newline="") as handle:
        yield from csv.DictReader(handle)


def count_csv_rows(path: Path) -> int:
    with path.open(encoding="utf-8-sig", newline="") as handle:
        reader = csv.reader(handle)
        next(reader, None)
        return sum(1 for _ in reader)


def cpf_valid(digits: str) -> bool:
    if len(digits) != 11 or len(set(digits)) == 1:
        return False
    values = [int(char) for char in digits]
    for length in (9, 10):
        weighted = sum((length + 1 - index) * values[index] for index in range(length))
        check = 0 if weighted % 11 < 2 else 11 - weighted % 11
        if values[length] != check:
            return False
    return True


def cnpj_valid(digits: str) -> bool:
    if len(digits) != 14 or len(set(digits)) == 1:
        return False
    values = [int(char) for char in digits]
    weight_sets = (
        (12, (5, 4, 3, 2, 9, 8, 7, 6, 5, 4, 3, 2)),
        (13, (6, 5, 4, 3, 2, 9, 8, 7, 6, 5, 4, 3, 2)),
    )
    for length, weights in weight_sets:
        weighted = sum(weight * values[index] for index, weight in enumerate(weights))
        check = 0 if weighted % 11 < 2 else 11 - weighted % 11
        if values[length] != check:
            return False
    return True


def scrub_text(text: str) -> tuple[str, Counter[str]]:
    """Remove common email, Brazilian phone, CPF, and CNPJ representations.

    Bare 11/14-digit identifiers are treated as CPF/CNPJ only when their check
    digits are valid. This avoids damaging ordinary numeric product models or
    order numbers. Formatted CPF/CNPJ patterns are always removed.
    """

    counts: Counter[str] = Counter()

    counts["email"] = len(RE_EMAIL.findall(text))
    text = RE_EMAIL.sub(PII_MARKERS["email"], text)

    def replace_cpf(match: re.Match[str]) -> str:
        token = match.group(0)
        if "." in token or cpf_valid(re.sub(r"\D", "", token)):
            counts["cpf"] += 1
            return PII_MARKERS["cpf"]
        return token

    def replace_cnpj(match: re.Match[str]) -> str:
        token = match.group(0)
        if "/" in token or cnpj_valid(re.sub(r"\D", "", token)):
            counts["cnpj"] += 1
            return PII_MARKERS["cnpj"]
        return token

    text = RE_CPF.sub(replace_cpf, text)
    text = RE_CNPJ.sub(replace_cnpj, text)

    counts["phone"] = len(RE_PHONE_BR.findall(text)) + len(RE_PHONE_SERVICE.findall(text))
    text = RE_PHONE_BR.sub(PII_MARKERS["phone"], text)
    text = RE_PHONE_SERVICE.sub(PII_MARKERS["phone"], text)
    return text, counts


def cache_guidance(cache: Path) -> str:
    return (
        "未找到可用的 kagglehub 缓存。请选择以下方式之一后重试：\n"
        f"1. 在临时环境安装 kagglehub（不要加入项目依赖），并下载官方数据集：\n"
        f"   python -m pip install kagglehub\n"
        f"   python -c \"import kagglehub; "
        f"print(kagglehub.dataset_download('{DATASET_HANDLE}'))\"\n"
        f"   然后将打印出的目录传给 --from-cache。\n"
        f"2. 在 Kaggle 页面 {SOURCE_URL} 选择 Version {DATASET_VERSION} 下载，"
        f"并将包含 9 个 CSV 的目录传给 --from-cache。\n"
        f"当前缓存路径：{cache}"
    )


def validate_cache(cache: Path) -> None:
    if not cache.is_dir():
        raise CacheError(cache_guidance(cache))
    missing = [name for name in RAW_FILES if not (cache / name).is_file()]
    if missing:
        raise CacheError(
            cache_guidance(cache)
            + "\n缓存目录缺少以下文件："
            + ", ".join(missing)
        )


def copy_raw(cache: Path) -> list[dict[str, object]]:
    validate_cache(cache)
    RAW_DIR.mkdir(parents=True, exist_ok=True)
    records: list[dict[str, object]] = []
    for name in RAW_FILES:
        source = cache / name
        destination = RAW_DIR / name
        source_hash = sha256_file(source)
        source_size = source.stat().st_size
        if destination.is_file() and sha256_file(destination) == source_hash:
            note = "reused-identical-raw"
        else:
            atomic_copy(source, destination)
            note = "copied-from-kagglehub-cache"
        destination_hash = sha256_file(destination)
        if destination_hash != source_hash or destination.stat().st_size != source_size:
            raise RuntimeError(f"raw 复制校验失败：{name}")
        records.append(
            {
                "source": SOURCE,
                "url": SOURCE_URL,
                "version": DATASET_VERSION,
                "cache_path": f"kagglehub:{DATASET_HANDLE}@{DATASET_VERSION}",
                "raw_file": name,
                "bytes": source_size,
                "sha256": source_hash,
                "copied_at_utc": utc_now(),
                "note": note,
            }
        )
        print(f"[raw] {name}: {source_size} bytes ({note})")
    atomic_write_csv(PROVENANCE, PROVENANCE_FIELDS, ([r[key] for key in PROVENANCE_FIELDS] for r in records))
    return records


def load_lookups() -> tuple[
    dict[str, str],
    dict[str, str],
    dict[str, str],
    dict[str, str],
    dict[str, list[str]],
]:
    customers: dict[str, str] = {}
    with (RAW_DIR / "olist_customers_dataset.csv").open(encoding="utf-8-sig", newline="") as handle:
        for row in csv.DictReader(handle):
            customers[row["customer_id"]] = row["customer_state"]

    orders: dict[str, str] = {}
    with (RAW_DIR / "olist_orders_dataset.csv").open(encoding="utf-8-sig", newline="") as handle:
        for row in csv.DictReader(handle):
            orders[row["order_id"]] = row["customer_id"]

    products: dict[str, str] = {}
    with (RAW_DIR / "olist_products_dataset.csv").open(encoding="utf-8-sig", newline="") as handle:
        for row in csv.DictReader(handle):
            products[row["product_id"]] = row["product_category_name"]

    translations: dict[str, str] = {}
    with (RAW_DIR / "product_category_name_translation.csv").open(
        encoding="utf-8-sig", newline=""
    ) as handle:
        for row in csv.DictReader(handle):
            translations[row["product_category_name"]] = row["product_category_name_english"]

    items: dict[str, list[str]] = defaultdict(list)
    with (RAW_DIR / "olist_order_items_dataset.csv").open(encoding="utf-8-sig", newline="") as handle:
        for row in csv.DictReader(handle):
            product_id = row["product_id"]
            if product_id not in items[row["order_id"]]:
                items[row["order_id"]].append(product_id)
    return customers, orders, products, translations, items


def build_tables() -> tuple[list[list[object]], list[list[object]], dict[str, object]]:
    customers, orders, products, translations, items = load_lookups()
    main_rows: list[list[object]] = []
    mapping_rows: list[list[object]] = []
    seen_review_ids: set[str] = set()
    first_order_by_review: dict[str, str] = {}
    duplicate_ids: set[str] = set()
    conflicting_duplicate_ids: set[str] = set()
    order_reviews: dict[str, set[str]] = defaultdict(set)
    pii_counts: Counter[str] = Counter()
    stats: Counter[str] = Counter()
    creation_dates: list[str] = []
    answer_dates: list[str] = []

    for row in iter_csv(RAW_DIR / "olist_order_reviews_dataset.csv"):
        stats["raw_review_rows"] += 1
        review_id = row["review_id"]
        order_id = row["order_id"]
        if review_id in seen_review_ids:
            stats["duplicate_rows_dropped"] += 1
            duplicate_ids.add(review_id)
            if first_order_by_review[review_id] != order_id:
                conflicting_duplicate_ids.add(review_id)
            continue
        seen_review_ids.add(review_id)
        first_order_by_review[review_id] = order_id

        if order_id not in orders:
            raise RuntimeError(f"评论 {review_id} 的 order_id 不在 orders 表中：{order_id}")
        customer_id = orders[order_id]
        if customer_id not in customers:
            raise RuntimeError(f"订单 {order_id} 的 customer_id 不在 customers 表中：{customer_id}")
        customer_state = customers[customer_id]
        product_ids = sorted(items.get(order_id, []))
        missing_products = [product_id for product_id in product_ids if product_id not in products]
        if missing_products:
            raise RuntimeError(f"订单 {order_id} 含未知 product_id：{missing_products[:3]}")

        title, title_pii = scrub_text(row["review_comment_title"])
        message, message_pii = scrub_text(row["review_comment_message"])
        pii_counts.update(title_pii)
        pii_counts.update(message_pii)
        if sum(title_pii.values()) + sum(message_pii.values()) > 0:
            stats["pii_rows_affected"] += 1

        title_truncated = len(title) > MAX_COMMENT_CHARS
        message_truncated = len(message) > MAX_COMMENT_CHARS
        title = title[:MAX_COMMENT_CHARS]
        message = message[:MAX_COMMENT_CHARS]
        truncated = title_truncated or message_truncated
        empty_comment = not title.strip() and not message.strip()

        stats["empty_comment_rows"] += int(empty_comment)
        stats["truncated_count"] += int(truncated)
        stats["title_truncated_count"] += int(title_truncated)
        stats["message_truncated_count"] += int(message_truncated)
        stats["multi_product_reviews"] += int(len(product_ids) > 1)
        stats["reviews_without_items"] += int(not product_ids)

        creation_dates.append(row["review_creation_date"])
        answer_dates.append(row["review_answer_timestamp"])
        order_reviews[order_id].add(review_id)
        main_rows.append(
            [
                review_id,
                order_id,
                row["review_score"],
                title,
                message,
                row["review_creation_date"],
                row["review_answer_timestamp"],
                customer_state,
                len(product_ids),
                "|".join(product_ids),
                empty_comment,
                truncated,
                title_truncated,
                message_truncated,
                bool(sum(title_pii.values()) + sum(message_pii.values())),
            ]
        )
        for product_id in product_ids:
            category_pt = products[product_id]
            category_en = translations.get(category_pt, "")
            mapping_rows.append(
                [
                    review_id,
                    order_id,
                    product_id,
                    category_en or category_pt,
                    category_pt,
                    category_en,
                ]
            )

    main_rows.sort(key=lambda row: (str(row[5]), str(row[0])))
    mapping_rows.sort(key=lambda row: (str(row[0]), str(row[2])))
    stats["rows"] = len(main_rows)
    stats["review_products_rows"] = len(mapping_rows)
    stats["duplicate_review_ids"] = len(duplicate_ids)
    stats["duplicate_review_id_conflicts"] = len(conflicting_duplicate_ids)
    stats["orders_with_multiple_reviews"] = sum(len(values) > 1 for values in order_reviews.values())
    stats["date_start"] = min(creation_dates)
    stats["date_end"] = max(creation_dates)
    stats["answer_start"] = min(answer_dates)
    stats["answer_end"] = max(answer_dates)
    for pii_type in PII_TYPES:
        stats[f"pii_{pii_type}"] = pii_counts[pii_type]
    return main_rows, mapping_rows, dict(stats)


def build_manifest(
    cache: Path,
    stats: dict[str, object],
    raw_counts: dict[str, int],
    provenance_records: list[dict[str, object]],
) -> dict[str, object]:
    pii_counts = {pii_type: int(stats[f"pii_{pii_type}"]) for pii_type in PII_TYPES}
    pii_counts["total"] = sum(pii_counts.values())
    pii_counts["rows_affected"] = int(stats["pii_rows_affected"])
    return {
        "window_start": WINDOW_START,
        "window_end": WINDOW_END,
        "source": SOURCE,
        "tier": "L1",
        "license": LICENSE,
        "license_url": LICENSE_URL,
        "requires_credential": False,
        "commercial_ok": False,
        "sharealike_required": True,
        "source_url": SOURCE_URL,
        "dataset_handle": DATASET_HANDLE,
        "dataset_version": DATASET_VERSION,
        "cache_path": f"kagglehub:{DATASET_HANDLE}@{DATASET_VERSION}",
        "generated_at_utc": utc_now(),
        "market": "BR",
        "language": "pt",
        "historical_snapshot": True,
        "actual_data_years": [2016, 2017, 2018],
        "window_note": (
            "window_start/window_end 仅保留项目全局 2021-01-01/2026-12-31 元数据；"
            "本源是 2016–2018 历史快照，不按该窗口过滤，也不声称覆盖 2021–2026。"
        ),
        "main_table": MAIN_TABLE,
        "mapping_table": MAPPING_TABLE,
        "rows": int(stats["rows"]),
        "review_products_rows": int(stats["review_products_rows"]),
        "raw_review_rows": int(stats["raw_review_rows"]),
        "raw_file_count": len(RAW_FILES),
        "raw_total_bytes": sum(int(record["bytes"]) for record in provenance_records),
        "raw_row_counts": raw_counts,
        "actual_date_range": {
            "start": str(stats["date_start"])[:10],
            "end": str(stats["date_end"])[:10],
            "field": "review_creation_date",
        },
        "actual_answer_timestamp_range": {
            "start": stats["answer_start"],
            "end": stats["answer_end"],
            "field": "review_answer_timestamp",
        },
        "time_coverage_applicable": False,
        "time_coverage_note": "历史静态快照，不是当前时间窗内的连续发布源，密度校验不适用。",
        "coverage_complete": True,
        "coverage_note": (
            "9/9 个原始 CSV 已完整复制并处理；coverage_complete 表示文件完整性，"
            "不表示覆盖 2021–2026。主表按 review_id 显式去重，重复行计数见 dedup。"
        ),
        "dedup": {
            "key": "review_id",
            "policy": "保留 raw 中首次出现的记录；重复行不进入主表，raw 原样保留",
            "duplicate_review_ids": int(stats["duplicate_review_ids"]),
            "duplicate_rows_dropped": int(stats["duplicate_rows_dropped"]),
            "duplicate_review_id_conflicts": int(stats["duplicate_review_id_conflicts"]),
            "conflict_note": "冲突指同一 review_id 在 raw 中关联不同 order_id；首次记录为规范记录",
        },
        "empty_comment_rows": int(stats["empty_comment_rows"]),
        "multi_product_reviews": int(stats["multi_product_reviews"]),
        "reviews_without_items": int(stats["reviews_without_items"]),
        "orders_with_multiple_reviews": int(stats["orders_with_multiple_reviews"]),
        "order_level_reviews": True,
        "multi_product_order_reviews": True,
        "public_review_permalink": False,
        "pii_scrubbed": list(PII_TYPES),
        "pii_counts": pii_counts,
        "pii_policy": (
            "仅清洗主表 review_comment_title/review_comment_message；"
            "邮箱、巴西电话、格式化 CPF/CNPJ 直接替换，裸 11/14 位 CPF/CNPJ "
            "仅在校验位有效时替换，避免误清洗正常商品型号；raw 保留原文。"
        ),
        "truncated_count": int(stats["truncated_count"]),
        "truncation": {
            "max_chars_per_field": MAX_COMMENT_CHARS,
            "rows": int(stats["truncated_count"]),
            "title_rows": int(stats["title_truncated_count"]),
            "message_rows": int(stats["message_truncated_count"]),
        },
        "attribution": (
            "Source: Olist Brazilian E-Commerce Dataset, "
            "olistbr/brazilian-ecommerce on Kaggle, Version 2, CC BY-NC-SA 4.0."
        ),
        "raw_default_public": False,
        "raw_gitignore_pattern": "data/sources/*/raw/",
        "caveats": [
            "评论粒度是订单级，不是单商品级；同一评论可关联订单中的多个商品。",
            "olist_review_products.csv 表示订单商品共现，不表示评论明确评价了每个商品。",
            "源数据没有公开的单条评论永久链接，不能把数据集页面冒充评论 permalink。",
            "同一 review_id 在 raw 中存在关联不同 order_id 的重复记录；主表保留首次记录并计数。",
            "部分评论没有 order_items，product_count=0 且不出现在映射表。",
            "数据为巴西市场历史快照，不得冒充德国/欧洲市场证据。",
            "CC BY-NC-SA 4.0 仅限非商业使用，须署名并采用相同方式共享衍生数据。",
        ],
    }


def write_readme(stats: dict[str, object], manifest: dict[str, object]) -> None:
    pii = manifest["pii_counts"]
    assert isinstance(pii, dict)
    date_range = manifest["actual_date_range"]
    assert isinstance(date_range, dict)
    answer_range = manifest["actual_answer_timestamp_range"]
    assert isinstance(answer_range, dict)
    dedup = manifest["dedup"]
    assert isinstance(dedup, dict)
    lines = [
        "# Olist 巴西电商评论数据源（L1）",
        "",
        "## 来源与许可",
        "",
        f"- 提供方：Olist；官方 Kaggle 数据集 `{DATASET_HANDLE}`，Version {DATASET_VERSION}。",
        f"- 来源：{SOURCE_URL}",
        "- 数据性质：真实、匿名的巴西电商订单与评论历史快照，评论为葡萄牙语。",
        f"- 许可：**{LICENSE}**，仅限**非商业**使用；须署名、保留许可，并以**相同方式共享（ShareAlike）**衍生数据。",
        f"- 许可文本：`../../licenses/CC-BY-NC-SA-4.0.txt`；官方说明：{LICENSE_URL}",
        "- 证据层级：`tier=L1`（一手消费者反馈数据），但市场是巴西，不是德国/欧洲。",
        "",
        "## 范围与实际行数",
        "",
        f"- 主表 `{MAIN_TABLE}`：**{int(stats['rows']):,} 行**，每行一个去重后的 `review_id`。",
        f"- 映射表 `{MAPPING_TABLE}`：**{int(stats['review_products_rows']):,} 行**，每行一个 `review_id ↔ product_id`。",
        f"- 原始评论行：{int(stats['raw_review_rows']):,}；重复 review_id {int(stats['duplicate_review_ids']):,} 个，丢弃重复行 {int(stats['duplicate_rows_dropped']):,} 行。",
        f"- 实际评论日期：{date_range['start']} 至 {date_range['end']}；回答时间：{answer_range['start']} 至 {answer_range['end']}。",
        "- 项目全局 `window_start/window_end` 仍写为 2021-01-01/2026-12-31，但本源是 **2016–2018 历史快照**，不按该窗口过滤，也不声称覆盖 2021–2026。",
        "- `coverage_complete=true` 表示 9/9 个原始 CSV 完整落地并处理；`time_coverage_applicable=false`。",
        "",
        "## 文件与字段",
        "",
        f"- `{MAIN_TABLE}`：评论级主表。",
        f"- `{MAPPING_TABLE}`：评论—商品映射，含 `category`（优先英文，缺失回退葡萄牙语）、`category_pt`、`category_en`。",
        "- `provenance.csv`：逐 raw 文件记录来源 URL、版本、缓存路径、字节数、SHA-256 与复制时间。",
        "- `manifest.json`：机器可读许可、行数、日期、清洗计数、去重与 caveat。",
        "- `raw/`：9 个原始 CSV，按原字节复制，默认不入公开仓库。",
        "",
        "### 主表字段",
        "",
        "| 字段 | 含义 |",
        "|---|---|",
        "| `review_id` | Olist 原生评论 ID；主表主键，按首次出现去重 |",
        "| `order_id` | 评论关联订单 |",
        "| `review_score` | 1–5 评分 |",
        "| `review_comment_title` | 评论标题，PII 清洗后最多 1000 字符 |",
        "| `review_comment_message` | 评论正文，PII 清洗后最多 1000 字符 |",
        "| `review_creation_date` / `review_answer_timestamp` | 源评论创建与回答时间 |",
        "| `customer_state` | 客户所在巴西州，来自 customers |",
        "| `product_count` | 订单中去重后的不同商品数 |",
        "| `product_ids` | 商品 ID，按字典序用 `|` 分隔 |",
        "| `is_empty_comment` | 标题与正文清洗后均为空；空评论保留不删 |",
        "| `truncated` | 标题或正文是否发生 1000 字符截断 |",
        "| `title_truncated` / `message_truncated` | 分别标记标题、正文截断 |",
        "| `pii_cleaned` | 该行是否发生至少一次 PII 替换 |",
        "",
        "### 映射表字段",
        "",
        "| 字段 | 含义 |",
        "|---|---|",
        "| `review_id` / `order_id` | 主表评论与订单外键 |",
        "| `product_id` | 订单商品 ID |",
        "| `category` | 英文类目优先；无翻译时使用葡萄牙语类目 |",
        "| `category_pt` / `category_en` | 原始与翻译类目 |",
        "",
        "## 关联与去重口径",
        "",
        "1. `olist_order_reviews_dataset.review_id` 去重，保留 raw 中首次出现的记录；原始重复行仍完整保留在 `raw/`。",
        "2. 评论 `order_id → orders.customer_id → customers.customer_state` 关联客户州。",
        "3. 评论 `order_id → order_items.product_id → products.product_category_name`，再用翻译表补英文类目。",
        "4. `product_ids` 与映射表均按不同 `product_id` 去重；订单无商品时 `product_count=0`、`product_ids` 为空，且不生成映射行。",
        f"5. 本次重复 review_id {int(stats['duplicate_review_ids']):,} 个，其中 {int(stats['duplicate_review_id_conflicts']):,} 个在 raw 中关联不同订单；这是源数据异常，不是本地联结扩大。",
        "",
        "## PII 与截断",
        "",
        "仅清洗主表评论文本，不触碰 `product_id`、订单号或正常商品型号；`raw/` 保留原文。",
        "",
        "| 类型 | 替换标记 | 本次计数 |",
        "|---|---|---:|",
        f"| 邮箱 | `[email-removed]` | {pii['email']} |",
        f"| 巴西电话 | `[phone-removed]` | {pii['phone']} |",
        f"| CPF | `[cpf-removed]` | {pii['cpf']} |",
        f"| CNPJ | `[cnpj-removed]` | {pii['cnpj']} |",
        "",
        f"PII 替换总数 {pii['total']}，影响 {pii['rows_affected']} 行。裸 11/14 位数字仅在 CPF/CNPJ 校验位有效时清洗，以避免误伤商品型号。",
        f"标题、正文各最多保留 {MAX_COMMENT_CHARS} 字符；本次 `truncated={int(stats['truncated_count'])}`（标题 {int(stats['title_truncated_count'])}，正文 {int(stats['message_truncated_count'])}）。",
        "",
        "## 限制与使用注意",
        "",
        "- **订单级评论**：评论可能针对整单，不可直接当作某一个商品的评价。",
        "- **多商品订单**：映射表表示订单内共现，不表示评论明确评价每个商品。",
        "- **无公开评论永久链接**：源数据没有单条评论 permalink；引用时应注明数据集、版本与 `review_id`。",
        f"- **空评论与无商品评论**：空评论 {int(stats['empty_comment_rows']):,} 行；无 `order_items` 的评论 {int(stats['reviews_without_items']):,} 行，均保留在主表。",
        f"- **多商品评论**：{int(stats['multi_product_reviews']):,} 行关联多个不同商品。",
        "- **市场边界**：巴西数据不得冒充德国/欧洲消费者证据。",
        "- **原始数据默认不入库**：`.gitignore` 已覆盖 `data/sources/*/raw/`；若其他环境未覆盖，请保持 raw 仅本地保存，不要提交。脚本不会修改 `.gitignore`。",
        "",
        "## 复现",
        "",
        "脚本仅使用 Python 标准库，不需要把 `kagglehub` 加入项目依赖。",
        "",
        "```bash",
        "# 默认优先使用本机 kagglehub Version 2 缓存",
        "python data/sources/_scripts/fetch_olist.py",
        "",
        "# 显式指定包含 9 个 CSV 的缓存/下载目录",
        f"python data/sources/_scripts/fetch_olist.py --from-cache \"{DEFAULT_CACHE}\"",
        "",
        "# 只读自检：行数、主键、联结、PII 残留、截断、manifest 与 raw 哈希",
        "python data/sources/_scripts/fetch_olist.py --check",
        "```",
        "",
        "缓存不存在时，可在临时环境执行以下命令获取官方数据集，再把输出的目录传给 `--from-cache`：",
        "",
        "```bash",
        "python -m pip install kagglehub",
        f"python -c \"import kagglehub; print(kagglehub.dataset_download('{DATASET_HANDLE}'))\"",
        "```",
        "",
        "如需固定 Version 2，也可在 Kaggle 页面选择 Version 2 下载。所有输出均采用同目录临时文件 + `os.replace` 原子替换。",
        "",
        "## 许可义务",
        "",
        "- **非商业**：`commercial_ok=false`，不得用于商业用途。",
        "- **署名**：保留来源、版本与 CC BY-NC-SA 4.0 许可声明。",
        "- **ShareAlike**：分发修改/衍生数据时，必须以 CC BY-NC-SA 4.0 或兼容的相同方式共享。",
        "- **无额外限制**：不得施加法律条款或技术措施限制他人依许可行使权利。",
        "",
    ]
    atomic_write_text(README, "\n".join(lines))
    assert manifest["rows"] == stats["rows"]


def generate(cache: Path) -> int:
    validate_cache(cache)
    print(f"[cache] {cache.resolve()}")
    provenance_records = copy_raw(cache)
    main_rows, mapping_rows, stats = build_tables()
    atomic_write_csv(OUT / MAIN_TABLE, MAIN_FIELDS, main_rows)
    atomic_write_csv(OUT / MAPPING_TABLE, MAPPING_FIELDS, mapping_rows)
    raw_counts = {name: count_csv_rows(RAW_DIR / name) for name in RAW_FILES}
    manifest = build_manifest(cache, stats, raw_counts, provenance_records)
    atomic_write_text(MANIFEST, json.dumps(manifest, ensure_ascii=False, indent=2) + "\n")
    write_readme(stats, manifest)
    print(
        f"[done] reviews={stats['rows']} review_products={stats['review_products_rows']} "
        f"duplicates_dropped={stats['duplicate_rows_dropped']} "
        f"pii={sum(int(stats[f'pii_{name}']) for name in PII_TYPES)} "
        f"truncated={stats['truncated_count']}"
    )
    return 0


def check_outputs() -> list[str]:
    errors: list[str] = []
    required = [MAIN_TABLE, MAPPING_TABLE, "provenance.csv", "manifest.json", "README.md"]
    required.extend(f"raw/{name}" for name in RAW_FILES)
    for relative in required:
        if not (OUT / relative).is_file():
            errors.append(f"缺文件：{relative}")
    if errors:
        return errors

    try:
        manifest = json.loads(MANIFEST.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        return [f"manifest 无法读取：{exc}"]
    if not isinstance(manifest, dict):
        return ["manifest 顶层不是对象"]

    expected_manifest = {
        "window_start": WINDOW_START,
        "window_end": WINDOW_END,
        "source": SOURCE,
        "tier": "L1",
        "license": LICENSE,
        "requires_credential": False,
        "commercial_ok": False,
        "time_coverage_applicable": False,
        "coverage_complete": True,
        "dataset_version": DATASET_VERSION,
    }
    for key, expected in expected_manifest.items():
        if manifest.get(key) != expected:
            errors.append(f"manifest {key}={manifest.get(key)!r}，期望 {expected!r}")

    with PROVENANCE.open(encoding="utf-8-sig", newline="") as handle:
        provenance_rows = list(csv.DictReader(handle))
    provenance_by_file = {row.get("raw_file", ""): row for row in provenance_rows}
    if len(provenance_rows) != len(RAW_FILES):
        errors.append(f"provenance 行数 {len(provenance_rows)}，期望 {len(RAW_FILES)}")
    for name in RAW_FILES:
        path = RAW_DIR / name
        record = provenance_by_file.get(name)
        if record is None:
            errors.append(f"provenance 缺 {name}")
            continue
        try:
            declared_bytes = int(record.get("bytes") or -1)
        except ValueError:
            declared_bytes = -1
        actual_bytes = path.stat().st_size
        actual_hash = sha256_file(path)
        if declared_bytes != actual_bytes:
            errors.append(f"{name} provenance 字节数 {declared_bytes} != {actual_bytes}")
        if record.get("sha256") != actual_hash:
            errors.append(f"{name} SHA-256 不匹配")
        if not record.get("url") or not record.get("cache_path"):
            errors.append(f"{name} provenance 缺来源 URL 或缓存路径")
        if str(record.get("version")) != str(DATASET_VERSION):
            errors.append(f"{name} provenance 版本不是 {DATASET_VERSION}")

    actual_raw_counts = {name: count_csv_rows(RAW_DIR / name) for name in RAW_FILES}
    if manifest.get("raw_row_counts") != actual_raw_counts:
        errors.append("manifest raw_row_counts 与实际 raw 行数不一致")
    if manifest.get("raw_review_rows") != actual_raw_counts["olist_order_reviews_dataset.csv"]:
        errors.append("manifest raw_review_rows 与原始评论行数不一致")

    main_path = OUT / MAIN_TABLE
    seen_review_ids: set[str] = set()
    expected_mapping: set[tuple[str, str]] = set()
    marker_counts: Counter[str] = Counter()
    empty_count = 0
    truncated_count = 0
    title_truncated_count = 0
    message_truncated_count = 0
    multi_product_count = 0
    without_items_count = 0
    creation_dates: list[str] = []
    answer_dates: list[str] = []
    main_rows = 0
    with main_path.open(encoding="utf-8-sig", newline="") as handle:
        reader = csv.DictReader(handle)
        header = set(reader.fieldnames or [])
        missing_fields = set(MAIN_FIELDS) - header
        if missing_fields:
            errors.append(f"主表缺字段：{sorted(missing_fields)}")
        for line_number, row in enumerate(reader, start=2):
            main_rows += 1
            review_id = row.get("review_id", "")
            order_id = row.get("order_id", "")
            if not review_id:
                errors.append(f"主表第 {line_number} 行 review_id 为空")
            elif review_id in seen_review_ids:
                errors.append(f"主表第 {line_number} 行 review_id 重复：{review_id}")
            else:
                seen_review_ids.add(review_id)
            if not order_id:
                errors.append(f"主表第 {line_number} 行 order_id 为空")

            title = row.get("review_comment_title", "")
            message = row.get("review_comment_message", "")
            if len(title) > MAX_COMMENT_CHARS or len(message) > MAX_COMMENT_CHARS:
                errors.append(f"主表第 {line_number} 行评论文本超过 {MAX_COMMENT_CHARS} 字符")
            title_flag = row.get("title_truncated") == "True"
            message_flag = row.get("message_truncated") == "True"
            truncated_flag = row.get("truncated") == "True"
            if row.get("truncated") not in {"True", "False"}:
                errors.append(f"主表第 {line_number} 行 truncated 非布尔文本")
            if truncated_flag != (title_flag or message_flag):
                errors.append(f"主表第 {line_number} 行 truncated 与字段标记不一致")
            if title_flag and len(title) != MAX_COMMENT_CHARS:
                errors.append(f"主表第 {line_number} 行标题标记截断但长度不是 {MAX_COMMENT_CHARS}")
            if message_flag and len(message) != MAX_COMMENT_CHARS:
                errors.append(f"主表第 {line_number} 行正文标记截断但长度不是 {MAX_COMMENT_CHARS}")

            empty_flag = row.get("is_empty_comment") == "True"
            if row.get("is_empty_comment") not in {"True", "False"}:
                errors.append(f"主表第 {line_number} 行 is_empty_comment 非布尔文本")
            if empty_flag != (not title.strip() and not message.strip()):
                errors.append(f"主表第 {line_number} 行 is_empty_comment 与实际不一致")

            raw_product_ids = row.get("product_ids", "")
            product_ids = raw_product_ids.split("|") if raw_product_ids else []
            if any(not product_id for product_id in product_ids):
                errors.append(f"主表第 {line_number} 行 product_ids 含空段")
            if len(product_ids) != len(set(product_ids)):
                errors.append(f"主表第 {line_number} 行 product_ids 重复")
            try:
                declared_count = int(row.get("product_count") or -1)
            except ValueError:
                declared_count = -1
            if declared_count != len(product_ids):
                errors.append(f"主表第 {line_number} 行 product_count 与 product_ids 不一致")
            expected_mapping.update((review_id, product_id) for product_id in product_ids)

            for text in (title, message):
                _, residual = scrub_text(text)
                if sum(residual.values()):
                    errors.append(f"主表第 {line_number} 行仍有 PII：{dict(residual)}")
                for pii_type, marker in PII_MARKERS.items():
                    marker_counts[pii_type] += text.count(marker)

            empty_count += int(empty_flag)
            truncated_count += int(truncated_flag)
            title_truncated_count += int(title_flag)
            message_truncated_count += int(message_flag)
            multi_product_count += int(len(product_ids) > 1)
            without_items_count += int(not product_ids)
            creation_dates.append(row.get("review_creation_date", ""))
            answer_dates.append(row.get("review_answer_timestamp", ""))

    if main_rows != int(manifest.get("rows") or -1):
        errors.append(f"manifest rows={manifest.get('rows')}，主表实际 {main_rows}")
    if manifest.get("empty_comment_rows") != empty_count:
        errors.append("manifest empty_comment_rows 与实际不一致")
    if manifest.get("truncated_count") != truncated_count:
        errors.append("manifest truncated_count 与实际不一致")
    if manifest.get("multi_product_reviews") != multi_product_count:
        errors.append("manifest multi_product_reviews 与实际不一致")
    if manifest.get("reviews_without_items") != without_items_count:
        errors.append("manifest reviews_without_items 与实际不一致")
    actual_range = manifest.get("actual_date_range")
    if not isinstance(actual_range, dict) or (
        actual_range.get("start") != min(creation_dates)[:10]
        or actual_range.get("end") != max(creation_dates)[:10]
    ):
        errors.append("manifest actual_date_range 与主表不一致")
    actual_answer_range = manifest.get("actual_answer_timestamp_range")
    if not isinstance(actual_answer_range, dict) or (
        actual_answer_range.get("start") != min(answer_dates)
        or actual_answer_range.get("end") != max(answer_dates)
    ):
        errors.append("manifest actual_answer_timestamp_range 与主表不一致")
    pii_manifest = manifest.get("pii_counts")
    if not isinstance(pii_manifest, dict):
        errors.append("manifest pii_counts 不是对象")
    else:
        for pii_type in PII_TYPES:
            if pii_manifest.get(pii_type) != marker_counts[pii_type]:
                errors.append(
                    f"manifest pii_counts.{pii_type}={pii_manifest.get(pii_type)}，"
                    f"主表标记 {marker_counts[pii_type]}"
                )
        if pii_manifest.get("total") != sum(marker_counts.values()):
            errors.append("manifest pii_counts.total 与主表标记总数不一致")

    mapping_path = OUT / MAPPING_TABLE
    seen_mapping: set[tuple[str, str]] = set()
    mapping_rows = 0
    with mapping_path.open(encoding="utf-8-sig", newline="") as handle:
        reader = csv.DictReader(handle)
        header = set(reader.fieldnames or [])
        missing_fields = set(MAPPING_FIELDS) - header
        if missing_fields:
            errors.append(f"映射表缺字段：{sorted(missing_fields)}")
        for line_number, row in enumerate(reader, start=2):
            mapping_rows += 1
            key = (row.get("review_id", ""), row.get("product_id", ""))
            if not all(key):
                errors.append(f"映射表第 {line_number} 行主键为空")
            elif key in seen_mapping:
                errors.append(f"映射表第 {line_number} 行主键重复：{key}")
            else:
                seen_mapping.add(key)
            if key[0] not in seen_review_ids:
                errors.append(f"映射表第 {line_number} 行 review_id 不在主表")
    if mapping_rows != int(manifest.get("review_products_rows") or -1):
        errors.append(f"manifest review_products_rows={manifest.get('review_products_rows')}，实际 {mapping_rows}")
    missing_mapping = expected_mapping - seen_mapping
    extra_mapping = seen_mapping - expected_mapping
    if missing_mapping:
        errors.append(f"映射表缺 {len(missing_mapping)} 个 review-product 对，示例 {sorted(missing_mapping)[:3]}")
    if extra_mapping:
        errors.append(f"映射表多 {len(extra_mapping)} 个 review-product 对，示例 {sorted(extra_mapping)[:3]}")

    readme = README.read_text(encoding="utf-8")
    for phrase in ("CC BY-NC-SA 4.0", "非商业", "ShareAlike", "订单级", "永久链接"):
        if phrase not in readme:
            errors.append(f"README 缺少必要说明：{phrase}")
    return errors


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--from-cache",
        type=Path,
        default=DEFAULT_CACHE,
        help="包含 9 个原始 CSV 的 kagglehub Version 2 缓存目录",
    )
    parser.add_argument(
        "--check",
        action="store_true",
        help="只读校验已生成产物；不访问缓存、不写文件",
    )
    args = parser.parse_args()
    reconfigure = getattr(sys.stdout, "reconfigure", None)
    if callable(reconfigure):
        reconfigure(encoding="utf-8", errors="replace")

    if args.check:
        errors = check_outputs()
        if errors:
            print(f"[check] 失败，共 {len(errors)} 项：")
            for error in errors[:30]:
                print(f"  - {error}")
            if len(errors) > 30:
                print(f"  ... 另有 {len(errors) - 30} 项")
            return 1
        manifest = json.loads(MANIFEST.read_text(encoding="utf-8"))
        print(
            f"[check] OK reviews={manifest['rows']} "
            f"review_products={manifest['review_products_rows']} "
            f"raw_files={manifest['raw_file_count']} "
            f"pii={manifest['pii_counts']['total']} "
            f"truncated={manifest['truncated_count']}"
        )
        return 0

    try:
        return generate(args.from_cache)
    except CacheError as exc:
        print(f"[error] {exc}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
