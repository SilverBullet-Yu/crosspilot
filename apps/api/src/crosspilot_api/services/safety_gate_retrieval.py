"""EU Safety Gate 近邻品类检索服务。

数据区：data/sources/eu_safety_gate/（ADR-0003 四件套），主表 3,255 条德国相关警报，
本服务只取近邻品类子集。全部数据本地读取，零网络请求。

关于 source_url 的处理方式：
- 主表 source_url 由 raw XML 每条 <notifications> 的官方 <reference> 原样持久化，
  运行期只读取主表，不依赖未入库的 raw/，也不拼接或推导链接。
- 缺少官方 URL 的记录直接报错，避免用未验证链接冒充可打开出处。
  受任务「零网络请求」约束，本机未做 HTTP 可达性核验。
"""

from __future__ import annotations

import csv
import re
import threading
from dataclasses import dataclass, replace
from datetime import date, datetime

from ..config import REPO_ROOT
from ..domain.evidence import EvidenceCard, EvidenceLevel, stance_of_card

SAFETY_GATE_DIR = REPO_ROOT / "data" / "sources" / "eu_safety_gate"
SAFETY_GATE_CSV = SAFETY_GATE_DIR / "safety_gate_de_alerts_2021_2026.csv"

# 近邻品类以 CSV category 列的实际字符串为准（README 用的是简称，不是原文）。
NEAR_NEIGHBOR_CATEGORIES: frozenset[str] = frozenset(
    {
        "Toys",
        "Childcare articles and children's equipment",  # README 简称 Childcare
        "Clothing, textiles and fashion items",  # README 简称 Clothing & textiles
        "Hobby/sports equipment",  # README 简称 Sports equipment
        "Chemical products",
    }
)

# 品类过滤结果条数（2026-11-21 实测）：五品类合计 519。
# README 写 488 = Toys 271 + Childcare 94 + Chemical products 66 + Clothing 57，
# 未计入 Hobby/sports equipment 31；按任务指定的五品类过滤，实际为 519。
# 数据区更新导致测试失败时，以实测数字更新此常量并复测。
EXPECTED_NEAR_NEIGHBOR_COUNT: int = 519

OFFICIAL_URL_PREFIX = "https://ec.europa.eu/safety-gate-alerts/screen/webReport/alertDetail/"
_OFFICIAL_URL_RE = re.compile(re.escape(OFFICIAL_URL_PREFIX) + r"[0-9]+")


@dataclass(frozen=True)
class SafetyGateRecord:
    """单条警报的检索记录：检索原文与已构建的证据卡绑定，避免每次请求重建。"""

    case_number: str
    #: 预拼接转小写的检索原文（product/product_name/brand/danger/measures）。
    search_blob: str
    card: EvidenceCard


def parse_publication_date(value: str) -> date:
    """主表 publication_date 为 DD/MM/YYYY（如 08/01/2021），解析失败直接抛错。"""
    return datetime.strptime(value.strip(), "%d/%m/%Y").date()


def resolve_source_url(case_number: str, source_url: str | None) -> str:
    """只接受主表中持久化的官方通知页 URL，缺失或异常时显式失败。"""
    url = source_url or ""
    if _OFFICIAL_URL_RE.fullmatch(url) is None:
        raise ValueError(f"警报 {case_number!r} 缺少有效的官方 source_url")
    return url


def _build_record(row: dict[str, str]) -> SafetyGateRecord:
    """把一行主表记录转成检索记录。字段缺失直接抛错，不做静默降级。"""
    case_number = (row.get("case_number") or "").strip()
    danger = (row.get("danger") or "").strip()
    measures = (row.get("measures") or "").strip()
    # excerpt：danger 优先，为空则用 measures，保留原文不翻译。
    excerpt = danger or measures
    if not case_number or not excerpt:
        raise ValueError(f"警报记录缺少 case_number 或摘录字段: {row.get('case_number')!r}")
    card = EvidenceCard(
        excerpt=excerpt,
        source_url=resolve_source_url(case_number, row.get("source_url")),
        language="en",  # danger/measures 为英文
        published_on=parse_publication_date(row.get("publication_date") or ""),
        level=EvidenceLevel.L3,
        sample_size=1,  # 单条警报即单卡
        market="de",
        source_id="eu_safety_gate",
        authorization="CC0-1.0",
    )
    # stance 一律走 stance_of_card 归一，不得手工指定绕过（L3 必然得到 insufficient）。
    card = replace(card, stance=stance_of_card(card))
    # 检索字段 = product + product_name + brand + danger + measures，预拼接转小写。
    blob = " ".join(
        (
            row.get("product") or "",
            row.get("product_name") or "",
            row.get("brand") or "",
            danger,
            measures,
        )
    ).lower()
    return SafetyGateRecord(case_number=case_number, search_blob=blob, card=card)


def _load_snapshot() -> tuple[SafetyGateRecord, ...]:
    """加载主表 → 先过滤近邻品类 → 逐条构建证据卡。主表自带 UTF-8 BOM。"""
    records: list[SafetyGateRecord] = []
    with SAFETY_GATE_CSV.open(encoding="utf-8-sig", newline="") as handle:
        reader = csv.DictReader[str](handle)
        for row in reader:
            if (row.get("category") or "") not in NEAR_NEIGHBOR_CATEGORIES:
                continue
            records.append(_build_record(row))
    return tuple(records)


_snapshot: tuple[SafetyGateRecord, ...] | None = None
_snapshot_lock = threading.Lock()


def get_snapshot() -> tuple[SafetyGateRecord, ...]:
    """取近邻品类快照。服务启动经 warm_cache 预热，请求期直接命中缓存，不重读数据区。"""
    global _snapshot
    if _snapshot is None:
        with _snapshot_lock:
            if _snapshot is None:
                _snapshot = _load_snapshot()
    return _snapshot


def warm_cache() -> None:
    """服务启动时预热缓存。数据区文件缺失或格式异常时不在启动期崩溃。

    捕获范围需覆盖整条构建链路的全部失败模式，否则启动期会崩在 lifespan：
    - OSError：主表缺失或不可读；
    - ValueError：publication_date 非 DD/MM/YYYY（parse_publication_date）、
      _build_record 必填字段或官方 source_url 缺失、EvidenceCard.__post_init__ 六字段校验。
    预热失败不改变语义：查询期 get_snapshot 会再次尝试并把真实异常抛给调用方。
    """
    try:
        get_snapshot()
    except (OSError, ValueError):
        return


def search_safety_gate(query: str) -> list[EvidenceCard]:
    """关键词检索：大小写不敏感，匹配 product/product_name/brand/danger/measures。

    空查询或零命中返回空列表，不报错。
    """
    needle = query.strip().lower()
    if not needle:
        return []
    return [record.card for record in get_snapshot() if needle in record.search_blob]


def search_safety_gate_multi(queries: list[str]) -> list[EvidenceCard]:
    """多检索式并集检索：逐词跑子串匹配，按 case_number 去重、保序。

    服务双语检索式扩展（services/query_expansion.py）：中文词与其英文等价式
    一起命中，对照矩阵不再因查询语言而缺一侧。空列表返回空。
    """
    needles = [q.strip().lower() for q in queries if q.strip()]
    if not needles:
        return []
    seen: set[str] = set()
    cards: list[EvidenceCard] = []
    for record in get_snapshot():
        if record.case_number in seen:
            continue
        if any(needle in record.search_blob for needle in needles):
            seen.add(record.case_number)
            cards.append(record.card)
    return cards


def build_real_questions(query: str, hits: int) -> list[str]:
    """L3 信号 → 待验证问题模板。

    只生成「推断/待验证假设」层的提示，不编造统计数字；
    hits 为本次命中的真实条数，用于如实描述信号量。
    """
    topic = query.strip() or "当前查询"
    if hits:
        return [
            (f"（推断/待验证假设）近邻品类 L3 监管信号中「{topic}」命中 {hits} 条警报——"
            "待验证：监管判定的危害属性是否同样是德国买家的实际顾虑？需 L1 一手评论复核。"),
            ("（推断/待验证假设）L3 监管记录不是消费者偏好表达，不得据此声称德国市场喜欢或排斥"
            "该产品——待接入 Amazon Reviews 后再下判断。"),
        ]
    return [
        (f"（推断/待验证假设）近邻品类 L3 信号未命中「{topic}」——待验证：该产品在德国是否"
        "本就少有监管记录？需官方门户复核并接入 L1 评论补证。"),
        "（推断/待验证假设）缺少有效数据不等于无风险——待验证：是否因品牌/品类关键词差异漏检？",
    ]
