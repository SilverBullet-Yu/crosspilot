"""校验演示数据的确定性清单与 SHA-256，防止合成证据静默漂移。"""

from __future__ import annotations

import argparse
import hashlib
import json
import sys
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO_ROOT / "apps" / "api" / "src"))

from crosspilot_api.domain.evidence import EvidenceCard
from crosspilot_api.services.demo_evidence import (
    DEMO_CONFLICT_CARDS,
    DEMO_L2_CARDS,
    DEMO_LIMITED_CARDS,
)

MANIFEST = REPO_ROOT / "data" / "demo" / "manifest.json"
SOURCE = "apps/api/src/crosspilot_api/services/demo_evidence.py"


def _canonical(payload: object) -> bytes:
    return json.dumps(payload, ensure_ascii=False, sort_keys=True, separators=(",", ":")).encode()


def _sha(payload: object) -> str:
    return hashlib.sha256(_canonical(payload)).hexdigest()


def build_manifest() -> dict[str, object]:
    from crosspilot_api.routers.evidence import EvidenceCardOut

    def cards_payload(cards: tuple[EvidenceCard, ...]) -> list[dict[str, object]]:
        return [EvidenceCardOut.from_card(card).model_dump(mode="json") for card in cards]

    conflict = cards_payload(DEMO_CONFLICT_CARDS)
    limited = cards_payload(DEMO_LIMITED_CARDS)
    l2 = cards_payload(DEMO_L2_CARDS)
    all_cards = conflict + limited + l2
    if not all(card["is_demo_data"] is True for card in all_cards):
        raise ValueError("演示清单只能包含 is_demo_data=true 的合成卡")
    if not all(str(card["source_url"]).startswith("https://example.com/") for card in all_cards):
        raise ValueError("演示卡必须使用 example.com 占位出处")
    scenarios = {
        "conflict": {"card_count": len(conflict), "sha256": _sha(conflict)},
        "limited": {"card_count": len(limited), "sha256": _sha(limited)},
        "l2": {"card_count": len(l2), "sha256": _sha(l2)},
    }
    return {
        "manifest_version": 1,
        "source": SOURCE,
        "synthetic_only": True,
        "market_effect_claim_allowed": False,
        "random_generation": False,
        "note": "现有演示卡为确定性手写合成数据；不使用随机种子，内容变化必须重跑清单。",
        "reproduction_command": ".venv/Scripts/python.exe scripts/check_demo_dataset.py --check",
        "scenarios": scenarios,
        "content_sha256": _sha({"scenarios": scenarios}),
    }


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--check", action="store_true", help="比较当前演示卡与已提交清单")
    mode.add_argument("--write", action="store_true", help="显式更新清单；正常交付使用 --check")
    parser.add_argument("--json", action="store_true", help="输出当前计算出的清单")
    args = parser.parse_args()
    current = build_manifest()
    if args.json:
        print(json.dumps(current, ensure_ascii=False, indent=2))
        return 0
    if args.write:
        MANIFEST.parent.mkdir(parents=True, exist_ok=True)
        MANIFEST.write_text(json.dumps(current, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
        print(f"[OK] 已更新 {MANIFEST.relative_to(REPO_ROOT)}: {current['content_sha256']}")
        return 0
    if not MANIFEST.is_file():
        print(f"[DRIFT] 缺少 {MANIFEST.relative_to(REPO_ROOT)}")
        return 1
    existing = json.loads(MANIFEST.read_text(encoding="utf-8"))
    if existing != current:
        print("[DRIFT] 演示数据或清单已变化；复核后运行 scripts/check_demo_dataset.py --write")
        return 1
    print(f"[OK] 演示数据清单一致: {current['content_sha256']}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
