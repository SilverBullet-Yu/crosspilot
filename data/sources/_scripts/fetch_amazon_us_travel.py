#!/usr/bin/env python3
"""从 Amazon Reviews 2023 的 Amazon_Fashion 分片抽取美国旅行收纳相关评论。"""

from __future__ import annotations

import argparse
import csv
import hashlib
import json
import re
import shutil
import sys
import time
import urllib.error
import urllib.request
from datetime import UTC, datetime
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from common import (
    UA,
    WINDOW_END,
    WINDOW_START,
    Call,
    Provenance,
    atomic_write_bytes,
    fetch,
    now_utc,
    write_csv,
    write_manifest,
)

SOURCES = Path(__file__).resolve().parents[1]
OUT = SOURCES / "amazon_us_travel"
RAW = OUT / "raw"
EXISTING_RAW = SOURCES / "amazon_reviews_2023" / "raw"
MIRROR = "https://hf-mirror.com"
REPO = "McAuley-Lab/Amazon-Reviews-2023"
RAW_BASE = f"{MIRROR}/datasets/{REPO}/resolve/main"
API_BASE = f"{MIRROR}/api/datasets/{REPO}"
CATEGORY = "Amazon_Fashion"
MAIN_TABLE = "amazon_us_travel_reviews_2021_2026.csv"
TITLE_MAX = 200
TEXT_MAX = 600
MIN_DENSITY = 0.5
KEYWORDS = (
    "packing cube", "packing cubes", "packing pouch", "travel organizer",
    "travel organiser", "luggage organizer", "luggage organiser", "shoe bag",
    "toiletry bag", "travel pouch", "compression bag", "duffel", "duffle",
    "weekender", "carry-on", "carry on", "travel bag", "suitcase", "luggage",
    "backpack",
)
EXCLUDE_TERMS = (
    "luggage tag", "suitcase tag", "bag tag", "label", "enamel pin", "brooch",
    "patch", "strap", "lock", "scale", "protector", "replacement", "accessories",
    "watch", "bassinet", "crib", "sequin", "badge", "fob", "shopping bag",
    "grocery", "drawstring", "toddler", "preschool", "schoolbag", "toy",
    "fortnite", "grenade",
)
RE_EMAIL = re.compile(r"[\w.+-]+@[\w-]+\.[\w.]+")
RE_PHONE = re.compile(r"(?<!\d)(?:\+\d{1,3}[\s-]?)?(?:\d[\s-]?){7,14}\d(?!\d)")


def review_id(dp: dict[str, object]) -> str:
    key = "|".join([
        str(dp.get("user_id") or ""),
        str(dp.get("asin") or ""),
        str(dp.get("timestamp") or ""),
    ])
    return hashlib.sha1(key.encode("utf-8")).hexdigest()[:16]


def scrub(text: str) -> tuple[str, int, int]:
    emails = len(RE_EMAIL.findall(text))
    phones = len(RE_PHONE.findall(text))
    text = RE_EMAIL.sub("[email-removed]", text)
    text = RE_PHONE.sub("[phone-removed]", text)
    return text, emails, phones


def tree_sizes(path: Path) -> dict[str, int]:
    if not path.exists():
        return {}
    items = json.loads(path.read_text(encoding="utf-8"))
    return {item["path"].split("/")[-1]: int(item.get("size") or 0) for item in items}


def load_sizes(prov: Provenance) -> dict[str, int]:
    sizes: dict[str, int] = {}
    for name in ("api_tree_review_categories.json", "api_tree_meta_categories.json"):
        path = EXISTING_RAW / name
        if not path.exists():
            body = fetch(f"{API_BASE}/tree/main/raw/{'review' if 'review' in name else 'meta'}_categories",
                         source="amazon_us_travel", prov=prov, timeout=90)
            if body is None:
                continue
            path.parent.mkdir(parents=True, exist_ok=True)
            atomic_write_bytes(path, body)
        sizes.update(tree_sizes(path))
    return sizes


def sha256_file(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def download(url: str, dest: Path, expected_size: int, prov: Provenance, note: str) -> bool:
    dest.parent.mkdir(parents=True, exist_ok=True)
    if dest.exists() and (expected_size == 0 or dest.stat().st_size == expected_size):
        digest = sha256_file(dest)
        prov.record(Call("amazon_us_travel", url, "cached", dest.stat().st_size, 0.0,
                         digest, now_utc(), f"{note} reused existing raw"))
        print(f"  [skip] {dest.name} 已存在（{dest.stat().st_size} 字节）")
        return True

    temporary = dest.with_name(dest.name + ".tmp")
    for attempt in range(1, 4):
        started = time.time()
        digest = hashlib.sha256()
        size = 0
        try:
            req = urllib.request.Request(url, headers={"User-Agent": UA})
            with urllib.request.urlopen(req, timeout=600) as response, temporary.open("wb") as handle:
                while True:
                    chunk = response.read(1024 * 1024)
                    if not chunk:
                        break
                    handle.write(chunk)
                    digest.update(chunk)
                    size += len(chunk)
            if expected_size and size != expected_size:
                raise ValueError(f"下载字节 {size} 与清单 {expected_size} 不一致")
            temporary.replace(dest)
            prov.record(Call("amazon_us_travel", url, 200, size, time.time() - started,
                             digest.hexdigest(), now_utc(), f"{note} attempt={attempt}"))
            print(f"  [ok] {dest.name} {size} 字节")
            return True
        except (urllib.error.URLError, TimeoutError, ValueError, OSError) as exc:
            prov.record(Call("amazon_us_travel", url, "ERR", size, time.time() - started,
                             digest.hexdigest(), now_utc(), f"{note} attempt={attempt} {type(exc).__name__}: {exc}"))
            temporary.unlink(missing_ok=True)
            if attempt < 3:
                time.sleep(8 * attempt)
    print(f"  [fail] {dest.name} 下载失败")
    return False


def matched_terms(dp: dict[str, object]) -> list[str]:
    parts = [str(dp.get("title") or ""), str(dp.get("main_category") or "")]
    parts.extend(str(value) for value in (dp.get("categories") or []))
    details = dp.get("details")
    if isinstance(details, dict):
        parts.extend(str(value) for value in details.values())
    haystack = " ".join(parts).lower()
    title = str(dp.get("title") or "").lower()
    if any(term in title for term in EXCLUDE_TERMS):
        return []
    return [keyword for keyword in KEYWORDS if keyword in haystack]


def load_meta() -> tuple[dict[str, dict[str, object]], dict[str, int]]:
    path = RAW / "meta_categories" / f"meta_{CATEGORY}.jsonl"
    lookup: dict[str, dict[str, object]] = {}
    stats = {"meta_records": 0, "matched_products": 0, "title_present": 0, "price_present": 0}
    with path.open(encoding="utf-8") as handle:
        for line in handle:
            line = line.strip()
            if not line:
                continue
            try:
                dp = json.loads(line)
            except json.JSONDecodeError:
                continue
            stats["meta_records"] += 1
            terms = matched_terms(dp)
            if not terms:
                continue
            parent = str(dp.get("parent_asin") or "")
            if not parent or parent in lookup:
                continue
            title = str(dp.get("title") or "")
            price = dp.get("price")
            stats["matched_products"] += 1
            stats["title_present"] += bool(title)
            stats["price_present"] += price not in (None, "", "None")
            lookup[parent] = {
                "item_title": title,
                "price_usd": "" if price in (None, "", "None") else str(price),
                "main_category": str(dp.get("main_category") or ""),
                "matched_terms": "|".join(terms),
            }
    return lookup, stats


def window_ms() -> tuple[int, int]:
    start = datetime.strptime(WINDOW_START, "%Y-%m-%d").replace(tzinfo=UTC)
    end = datetime.strptime(WINDOW_END, "%Y-%m-%d").replace(tzinfo=UTC)
    return int(start.timestamp() * 1000), int((end.timestamp() + 86399) * 1000)


def build_main(lookup: dict[str, dict[str, object]]) -> tuple[dict[str, object], dict[str, int], float]:
    path = RAW / "review_categories" / f"{CATEGORY}.jsonl"
    start_ms, end_ms = window_ms()
    rows: dict[str, list[object]] = {}
    stats: dict[str, object] = {
        "review_rows_total": 0,
        "rows_in_window": 0,
        "rows_matched_product": 0,
        "duplicates_dropped": 0,
        "empty_text_rows": 0,
        "text_truncated_rows": 0,
        "email_removed": 0,
        "phone_removed": 0,
    }
    years: dict[str, int] = {}
    dates: set[str] = set()
    with path.open(encoding="utf-8") as handle:
        for line in handle:
            line = line.strip()
            if not line:
                continue
            stats["review_rows_total"] = int(stats["review_rows_total"]) + 1
            try:
                dp = json.loads(line)
            except json.JSONDecodeError:
                continue
            ts = int(dp.get("timestamp") or 0)
            if not start_ms <= ts <= end_ms:
                continue
            stats["rows_in_window"] = int(stats["rows_in_window"]) + 1
            parent = str(dp.get("parent_asin") or "")
            if parent not in lookup:
                continue
            stats["rows_matched_product"] = int(stats["rows_matched_product"]) + 1
            rid = review_id(dp)
            if rid in rows:
                stats["duplicates_dropped"] = int(stats["duplicates_dropped"]) + 1
                continue
            meta = lookup[parent]
            title, email_count, phone_count = scrub(str(dp.get("title") or ""))
            text, text_email_count, text_phone_count = scrub(str(dp.get("text") or ""))
            stats["email_removed"] = int(stats["email_removed"]) + email_count + text_email_count
            stats["phone_removed"] = int(stats["phone_removed"]) + phone_count + text_phone_count
            text_truncated = len(text) > TEXT_MAX
            stats["text_truncated_rows"] = int(stats["text_truncated_rows"]) + text_truncated
            text = text[:TEXT_MAX]
            empty = not text.strip()
            stats["empty_text_rows"] = int(stats["empty_text_rows"]) + empty
            date_iso = datetime.fromtimestamp(ts / 1000, tz=UTC).strftime("%Y-%m-%d")
            dates.add(date_iso)
            years[date_iso[:4]] = years.get(date_iso[:4], 0) + 1
            rows[rid] = [
                rid, "us", CATEGORY, str(dp.get("asin") or ""), parent,
                str(meta["item_title"])[:TITLE_MAX], str(meta["price_usd"]),
                str(meta["main_category"]), str(meta["matched_terms"]),
                dp.get("rating"), title[:TITLE_MAX], text, ts, date_iso,
                bool(dp.get("verified_purchase")), int(dp.get("helpful_vote") or 0),
                empty, text_truncated, f"https://www.amazon.com/dp/{parent}",
                "product_page_not_review_permalink",
            ]

    ordered = sorted(rows.values(), key=lambda row: (str(row[13]), str(row[0])))
    write_csv(OUT / MAIN_TABLE, [
        "review_id", "market", "shard", "asin", "parent_asin", "item_title",
        "price_usd", "main_category", "matched_terms", "rating", "title", "text",
        "timestamp_ms", "review_date", "verified_purchase", "helpful_vote",
        "is_empty_text", "text_truncated", "source_url", "source_url_type",
    ], ordered)

    density = 0.0
    if dates:
        span = (datetime.strptime(max(dates), "%Y-%m-%d") - datetime.strptime(min(dates), "%Y-%m-%d")).days + 1
        density = len(dates) / span
    stats["rows_after_dedup"] = len(ordered)
    stats["dedup_key"] = "review_id = sha1(user_id|asin|timestamp)[:16]"
    stats["review_id_unique"] = len(ordered) == len(rows)
    stats["date_range"] = [min(dates), max(dates)] if dates else []
    stats["time_coverage_density"] = round(density, 4)
    return stats, years, density


def write_readme(stats: dict[str, object], years: dict[str, int]) -> None:
    text = f"""# Amazon Reviews 2023 — 美国旅行收纳相关评论

## 一、来源与许可

| 项 | 值 |
|---|---|
| 提供方 | McAuley Lab (UCSD)，`McAuley-Lab/Amazon-Reviews-2023` |
| 许可 | **Apache-2.0**，须保留许可声明 |
| 市场 | **Amazon.com 美国站**；官方字段无 marketplace/language |
| 分片 | `raw_review_{CATEGORY}` + `raw_meta_{CATEGORY}`，完整 raw 下载后本地筛选 |
| 证据层级 | L1（美国市场一手评论）；**对德国市场不构成 L1** |
| 接入日期 | 2026-11-30 |

## 二、筛选口径与覆盖不完整声明

**覆盖不完整：这是 Amazon_Fashion 品类内按商品元数据关键词筛选的旅行收纳相关子集，不是 Amazon 全站或该品类全量评论。**

关键词：{', '.join(KEYWORDS)}；排除词：{', '.join(EXCLUDE_TERMS)}。先按 meta 的标题、类目与 details 命中商品，再按 `parent_asin` 联结评论；时间窗为项目全局 2021-01-01 至 2026-12-31，但源数据止于 2023-09。实际写出 {stats['rows_after_dedup']} 条，年份分布 {years}，日期范围 {stats['date_range']}，时间密度 {stats['time_coverage_density']:.1%}。

## 三、主表与字段

- `{MAIN_TABLE}`：评论级主表，`review_id` 为 `sha1(user_id|asin|timestamp)[:16]` 稳定派生 ID，不是 Amazon 原生评论 ID。
- `source_url` 指向商品页，**不是单条评论永久链接**；`source_url_type` 显式标记这一点。
- `matched_terms` 记录商品元数据命中的旅行收纳关键词。
- `is_empty_text` 标记空正文；`text_truncated` 标记正文截断；raw 保留全文。
- `price_usd` 来自卖家元数据，只作商品标注，不进入消费者证据侧。

## 四、质量与隐私

- 评论分片总行数：{stats['review_rows_total']}；窗口内：{stats['rows_in_window']}；命中商品：{stats['rows_matched_product']}；去重后：{stats['rows_after_dedup']}。
- 去重丢弃：{stats['duplicates_dropped']}；空正文：{stats['empty_text_rows']}；正文截断：{stats['text_truncated_rows']}。
- PII 清洗：邮箱 {stats['email_removed']} 处、电话 {stats['phone_removed']} 处；主表不写 `user_id`。
- 原始分片保存在 `raw/`，默认不入公开仓库。

## 五、复现

```bash
.venv/Scripts/python.exe data/sources/_scripts/fetch_amazon_us_travel.py
.venv/Scripts/python.exe data/sources/_scripts/fetch_amazon_us_travel.py --check
```

脚本优先复用已存在且字节数一致的 raw；失败可重跑。provenance 记录下载 URL、字节数与 SHA-256。

## 六、使用约束

- 只可作为**美国市场**消费者反馈；不得冒充德国或欧洲结论。
- 不得用商品元数据中的卖家卖点替代消费者评论。
- 派生 `review_id` 与商品页链接不等同于原始评论 permalink；对外引用须说明。
- Apache-2.0 允许使用与再分发，但仍须履行许可声明与署名要求。
"""
    (OUT / "README.md").write_text(text, encoding="utf-8")


def check() -> int:
    required = [
        OUT / "README.md",
        OUT / "manifest.json",
        OUT / "provenance.csv",
        OUT / MAIN_TABLE,
        RAW / "meta_categories" / f"meta_{CATEGORY}.jsonl",
        RAW / "review_categories" / f"{CATEGORY}.jsonl",
    ]
    missing = [str(path) for path in required if not path.exists()]
    if missing:
        print("[check] 缺文件：")
        for path in missing:
            print(f"  - {path}")
        return 1
    manifest = json.loads((OUT / "manifest.json").read_text(encoding="utf-8"))
    with (OUT / MAIN_TABLE).open(encoding="utf-8-sig", newline="") as handle:
        rows = sum(1 for _ in csv.DictReader(handle))
    if rows != int(manifest.get("rows") or 0):
        print(f"[check] manifest rows={manifest.get('rows')} 与主表 {rows} 不一致")
        return 1
    sizes = tree_sizes(EXISTING_RAW / "api_tree_review_categories.json")
    sizes.update(tree_sizes(EXISTING_RAW / "api_tree_meta_categories.json"))
    for name, path in (
        (f"{CATEGORY}.jsonl", RAW / "review_categories" / f"{CATEGORY}.jsonl"),
        (f"meta_{CATEGORY}.jsonl", RAW / "meta_categories" / f"meta_{CATEGORY}.jsonl"),
    ):
        expected = sizes.get(name, 0)
        if expected and path.stat().st_size != expected:
            print(f"[check] {path.name} 字节数 {path.stat().st_size} != {expected}")
            return 1
    print(f"[check] OK：{rows} 条评论，raw 字节数与官方 tree 清单一致")
    return 0


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true", help="仅校验现有产物，不联网、不写文件")
    args = parser.parse_args()
    if args.check:
        return check()
    OUT.mkdir(parents=True, exist_ok=True)
    RAW.mkdir(parents=True, exist_ok=True)
    prov = Provenance("amazon_us_travel", OUT)
    sizes = load_sizes(prov)

    targets = [
        ("all_categories.txt", EXISTING_RAW / "all_categories.txt", f"{RAW_BASE}/all_categories.txt", RAW / "all_categories.txt"),
        ("dataset_readme.md", EXISTING_RAW / "dataset_readme.md", f"{RAW_BASE}/README.md", RAW / "dataset_readme.md"),
        (f"meta_{CATEGORY}.jsonl", None, f"{RAW_BASE}/raw/meta_categories/meta_{CATEGORY}.jsonl", RAW / "meta_categories" / f"meta_{CATEGORY}.jsonl"),
        (f"{CATEGORY}.jsonl", None, f"{RAW_BASE}/raw/review_categories/{CATEGORY}.jsonl", RAW / "review_categories" / f"{CATEGORY}.jsonl"),
    ]
    for size_key, copy_from, url, dest in targets:
        expected = sizes.get(size_key, 0)
        if copy_from is not None and copy_from.exists() and not dest.exists():
            dest.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(copy_from, dest)
            prov.record(Call("amazon_us_travel", url, "cached-copy", dest.stat().st_size, 0.0,
                             sha256_file(dest), now_utc(), f"{size_key} copied from existing source raw"))
            continue
        if not download(url, dest, expected, prov, size_key):
            prov.write()
            return 1

    lookup, meta_stats = load_meta()
    if not lookup:
        print("[fail] 商品元数据未命中旅行收纳关键词，拒绝写出空主表")
        prov.write()
        return 1
    stats, years, density = build_main(lookup)
    if not stats["rows_after_dedup"]:
        print("[fail] 筛选后无评论，拒绝写出空主表")
        prov.write()
        return 1
    stats["meta"] = meta_stats
    prov.write()
    write_readme(stats, years)
    write_manifest(OUT, {
        "source": "amazon_us_travel",
        "tier": "L1",
        "license": "Apache-2.0",
        "commercial_ok": True,
        "requires_credential": False,
        "pipeline": "hf-mirror.com /resolve/ 完整 Amazon_Fashion raw + 商品元数据关键词筛选 + 评论关联",
        "review_shard": f"raw_review_{CATEGORY}",
        "meta_shard": f"raw_meta_{CATEGORY}",
        "rows": stats["rows_after_dedup"],
        "years_covered": sorted(years),
        "year_counts": years,
        "time_coverage_density": round(density, 4),
        "time_coverage_sparse": density < MIN_DENSITY,
        "time_coverage_note": "Amazon_Fashion 内旅行收纳相关子集；源数据止于 2023-09，不是全站或全品类覆盖。",
        "coverage_complete": False,
        "coverage_note": "覆盖不完整：仅 Amazon_Fashion 品类内按元数据关键词命中的商品评论；未覆盖其他品类与未命中商品。",
        "market": "us",
        "tier_caveat": "美国市场一手评论，对德国市场不构成 L1 证据。",
        "source_url_caveat": "源数据无原生 review_id/评论 permalink；review_id 为稳定派生哈希，source_url 为商品页。",
        "keywords": list(KEYWORDS),
        "exclude_keywords": list(EXCLUDE_TERMS),
        "pii_scrubbed": ["email", "phone"],
        "text_truncation": {"title": TITLE_MAX, "text": TEXT_MAX},
        "quality_report": stats,
    })
    print(f"[amazon-us-travel] meta 命中商品 {meta_stats['matched_products']}，写出 {stats['rows_after_dedup']} 条评论")
    print(f"[amazon-us-travel] 主表 {OUT / MAIN_TABLE}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
