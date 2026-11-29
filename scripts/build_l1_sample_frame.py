"""L1 分层采样清单生成器（ADR-0005 A5）：美国市场 L1 试点 → 分层样本。

用途：服务「待办 #1 品牌方德国 L1 导出」到来之前，把分层采样纪律落在
已有真实数据上——采样框（层级 × 配额）与逐条样本（含溯源列）写入
data/sources/amazon_reviews_2023/l1_sample_frame.md，样本批次本身可走
ADR-0005 判定链（去重 → 抽取 → 门禁 → 区间）。

分层设计（星级 × 时间，两层交叉）：
- 星级层：1-2 星（负）/ 3 星（中性）/ 4-5 星（正），目标配额 1/3、1/6、1/2；
- 时间层：2021 / 2022 / 2023（该试点数据止于 2023-08）。
层内按 review_date 系统抽样（等距起点=各层内位次均值，可复现无种子波动）。

硬约束边界（如实入清单）：该数据为 Amazon.com 美国市场（manifest tier_caveat），
仅作 L1 试点与方法演练，不得写入德国市场偏好结论（ADR-0005 实数据跑通纪律）。

用法：.venv/Scripts/python.exe scripts/build_l1_sample_frame.py [--n 30]
"""

from __future__ import annotations

import argparse
import csv
from collections import defaultdict
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[1]
TABLE = REPO_ROOT / "data" / "sources" / "amazon_reviews_2023" / "amazon_reviews_2023_pilot_2021_2026.csv"
OUT = REPO_ROOT / "data" / "sources" / "amazon_reviews_2023" / "l1_sample_frame.md"

RATING_STRATA: tuple[tuple[str, object], ...] = (
    ("neg(1-2星)", lambda r: float(r) <= 2.0),
    ("neu(3星)", lambda r: float(r) == 3.0),
    ("pos(4-5星)", lambda r: float(r) >= 4.0),
)
RATING_WEIGHTS = {
    "neg(1-2星)": 1 / 3,
    "neu(3星)": 1 / 6,
    "pos(4-5星)": 1 / 2,
}
NEG_QUOTA_SHARE = 1 / 3
TIME_STRATA = ("2021", "2022", "2023")


def _time_layer(review_date: str) -> str:
    year = review_date[:4]
    return year if year in TIME_STRATA else ""


def _allocate(total: int, weights: dict[str, float]) -> dict[str, int]:
    if total < 0:
        raise ValueError("样本量不能为负数")
    if total == 0:
        return {key: 0 for key in weights}
    raw = {key: total * weight for key, weight in weights.items()}
    allocated = {key: int(value) for key, value in raw.items()}
    remainder = total - sum(allocated.values())
    order = sorted(weights, key=lambda key: (-(raw[key] - allocated[key]), list(weights).index(key)))
    for key in order[:remainder]:
        allocated[key] += 1
    return allocated


def _quota(n: int) -> dict[str, int]:
    return _allocate(n, RATING_WEIGHTS)


def _systematic_sample(cell: list[dict[str, str]], take: int) -> list[dict[str, str]]:
    if take <= 0:
        return []
    cell_sorted = sorted(cell, key=lambda r: (r.get("review_date") or "", r.get("review_id") or "", r.get("asin") or ""))
    take = min(take, len(cell_sorted))
    step = max(1, len(cell_sorted) // take)
    start = max(0, (len(cell_sorted) - take * step) // 2)
    return [cell_sorted[start + i * step] for i in range(take)]


def build_frame(n: int) -> tuple[list[dict[str, str]], dict[str, dict[str, int]]]:
    if n <= 0:
        raise ValueError("--n 必须为正整数")
    pool: dict[tuple[str, str], list[dict[str, str]]] = defaultdict(list)
    with TABLE.open(encoding="utf-8-sig", newline="") as handle:
        for row in csv.DictReader(handle):
            rating = row.get("rating") or ""
            time_layer = _time_layer(row.get("review_date") or "")
            if not rating or not time_layer:
                continue
            layer_name = next(
                (name for name, pred in RATING_STRATA if pred(rating)), None  # type: ignore[operator]
            )
            if layer_name is not None:
                pool[(layer_name, time_layer)].append(row)

    capacities = {
        layer: sum(len(pool.get((layer, time), [])) for time in TIME_STRATA)
        for layer, _ in RATING_STRATA
    }
    if sum(capacities.values()) < n:
        raise ValueError(f"采样框仅有 {sum(capacities.values())} 条，无法满足 n={n}")

    rating_quota = _quota(n)
    shortfall = 0
    for layer, quota in rating_quota.items():
        shortfall += max(0, quota - capacities[layer])
        rating_quota[layer] = min(quota, capacities[layer])
    if shortfall:
        spare = {
            layer: capacities[layer] - rating_quota[layer]
            for layer, _ in RATING_STRATA
            if capacities[layer] > rating_quota[layer]
        }
        total_spare = sum(spare.values())
        if total_spare < shortfall:
            raise ValueError("采样框层级容量不足，无法完成配额")
        extra = _allocate(shortfall, {key: value / total_spare for key, value in spare.items()})
        for layer, count in extra.items():
            rating_quota[layer] += count

    samples: list[dict[str, str]] = []
    strata_sizes: dict[str, dict[str, int]] = defaultdict(dict)
    for layer, _ in RATING_STRATA:
        cells = {time: pool.get((layer, time), []) for time in TIME_STRATA}
        for time, cell in cells.items():
            strata_sizes[layer][time] = len(cell)
        cell_quota = _allocate(rating_quota[layer], {time: 1 / len(TIME_STRATA) for time in TIME_STRATA})
        missing = rating_quota[layer] - sum(min(cell_quota[time], len(cells[time])) for time in TIME_STRATA)
        if missing:
            spare = {
                time: len(cells[time]) - cell_quota[time]
                for time in TIME_STRATA
                if len(cells[time]) > cell_quota[time]
            }
            total_spare = sum(spare.values())
            if total_spare < missing:
                raise ValueError(f"{layer} 时间层容量不足，无法完成配额")
            extra = _allocate(missing, {key: value / total_spare for key, value in spare.items()})
            for time, count in extra.items():
                cell_quota[time] += count
        for time in TIME_STRATA:
            samples.extend(_systematic_sample(cells[time], cell_quota[time]))

    samples.sort(key=lambda r: (r.get("review_date") or "", r.get("rating") or "", r.get("review_id") or ""))
    if len(samples) != n:
        raise ValueError(f"采样结果 {len(samples)} 条与目标 n={n} 不一致")
    return samples, dict(strata_sizes)


def render(samples: list[dict[str, str]], strata_sizes: dict[str, dict[str, int]], n: int) -> str:
    picked_by_layer: dict[str, int] = defaultdict(int)
    for row in samples:
        rating = float(row["rating"])
        layer = next(name for name, pred in RATING_STRATA if pred(rating))  # type: ignore[operator]
        picked_by_layer[layer] += 1
    target_quota = _quota(n)
    lines = [
        "# L1 分层采样清单（ADR-0005 A5 · 美国市场试点）",
        "",
        f"> 生成：scripts/build_l1_sample_frame.py --n {n} ｜ 采样框：星级×时间分层，",
        f"> 星级目标配额 neg/neu/pos = {tuple(target_quota.values())}（负向 ≥{NEG_QUOTA_SHARE:.0%}），",
        f"> 时间层 {'/'.join(TIME_STRATA)}（试点数据止于 2023-08），层内系统抽样（确定性、无种子）。",
        "",
        (
            "**硬约束边界（manifest tier_caveat 同源）**：本清单来自 Amazon.com 美国市场，"
            "仅作 L1 判定链方法演练（去重→抽取→门禁→区间），**不得写入德国市场偏好结论**。"
        ),
        "",
        "## 采样框（层级池大小 → 实采）",
        "",
        "| 星级层 | " + " | ".join(TIME_STRATA) + " | 层合计 |",
        "|---|" + "---|" * (len(TIME_STRATA) + 1),
    ]
    for name, _ in RATING_STRATA:
        cells = [str(strata_sizes.get(name, {}).get(time, 0)) for time in TIME_STRATA]
        lines.append(
            f"| {name} | " + " | ".join(cells)
            + f" | {picked_by_layer.get(name, 0)} 实采 / {target_quota[name]} 目标 |"
        )
    lines.extend([
        "",
        "## 样本清单（逐条可溯源：review_id/shard/asin/日期/星级）",
        "",
        "| # | review_id | review_date | rating | asin | shard | verified | 摘要（前 80 字符） |",
        "|---|---|---|---|---|---|---|---|",
    ])
    for index, row in enumerate(samples, 1):
        text = (row.get("title") or "") + " " + (row.get("text") or "")
        summary = text.strip()[:80].replace("|", "\\|")
        lines.append(
            f"| {index} | {row.get('review_id')} | {row.get('review_date')} | {row.get('rating')} | "
            f"{row.get('asin')} | {row.get('shard')} | {row.get('verified_purchase')} | {summary} |"
        )
    lines.extend([
        "",
        "## 下一步（判定链接线）",
        "",
        "1. 抽取层：对样本摘要跑规则立场基线（eval_stance_baseline.py 口径）或凭据到位后的 LLM 档；",
        "2. 判定层：domain.decide 端到端（去重 → 计数 → 门禁 → Wilson 区间 → 四状态）；",
        "3. 溯源：每条样本含 review_id/shard/asin/review_date，逐条可回原始 CSV 验证。",
        "",
    ])
    return "\n".join(lines)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--n", type=int, default=30, help="目标样本量（默认 30 = 判定门禁）")
    args = parser.parse_args()
    try:
        samples, strata_sizes = build_frame(args.n)
    except ValueError as exc:
        parser.error(str(exc))
    OUT.write_text(render(samples, strata_sizes, args.n), encoding="utf-8", newline="\n")
    picked = {r["rating"] for r in samples}
    print(f"[OK] {OUT.name}: {len(samples)} 条样本（星级覆盖 {sorted(picked)}，目标 n={args.n}）")


if __name__ == "__main__":
    main()
