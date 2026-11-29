"""校验共享证据 Schema 的规范指纹与关键不变量。

JSON Schema 规范负责结构校验，不定义语义 diff；本门禁用规范化 SHA-256
检测未声明的漂移，并单独锁定会影响判定安全的字段约束。
"""

from __future__ import annotations

import argparse
import hashlib
import json
from pathlib import Path
from typing import Any

REPO_ROOT = Path(__file__).resolve().parents[1]
SCHEMA = REPO_ROOT / "packages" / "contracts" / "evidence-card.schema.json"
MANIFEST = REPO_ROOT / "data" / "contracts" / "manifest.json"


def canonical_sha(payload: object) -> str:
    encoded = json.dumps(payload, ensure_ascii=False, sort_keys=True, separators=(",", ":"))
    return hashlib.sha256(encoded.encode("utf-8")).hexdigest()


def build_manifest(schema: dict[str, Any]) -> dict[str, object]:
    properties = schema.get("properties")
    if not isinstance(properties, dict):
        raise TypeError("schema.properties 必须是对象")
    invariants = {
        "additionalProperties": schema.get("additionalProperties"),
        "required": schema.get("required"),
        "level_enum": properties.get("level", {}).get("enum"),
        "stance_enum": properties.get("stance", {}).get("enum"),
        "sample_size": properties.get("sample_size"),
        "real_l1_required": schema.get("allOf", [{}])[0]
        .get("then", {})
        .get("required"),
        "real_l1_review_id_required": schema.get("allOf", [{}])[0]
        .get("then", {})
        .get("then", {})
        .get("required"),
    }
    expected = {
        "additionalProperties": False,
        "required": ["excerpt", "source_url", "language", "published_on", "level", "sample_size"],
        "level_enum": ["L1", "L2", "L3"],
        "stance_enum": ["support", "oppose", "insufficient"],
        "sample_size": {
            "type": ["integer", "null"],
            "minimum": 0,
            "description": "null 须在卡面标注偏差",
        },
        "real_l1_required": ["market", "source_id", "authorization", "authorization_ref"],
        "real_l1_review_id_required": ["review_id"],
    }
    mismatches = [key for key, value in expected.items() if invariants.get(key) != value]
    if mismatches:
        raise ValueError(f"Schema 安全不变量漂移: {', '.join(mismatches)}")
    return {
        "manifest_version": 1,
        "source": "packages/contracts/evidence-card.schema.json",
        "schema_draft": schema.get("$schema"),
        "sha256": canonical_sha(schema),
        "invariants": invariants,
        "note": "规范哈希检测未声明漂移；关键不变量独立校验。语义兼容性仍需领域测试。",
    }


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--check", action="store_true", help="比较当前 Schema 与已提交清单")
    mode.add_argument("--write", action="store_true", help="显式更新清单")
    mode.add_argument("--json", action="store_true", help="输出当前清单")
    args = parser.parse_args()
    schema = json.loads(SCHEMA.read_text(encoding="utf-8"))
    current = build_manifest(schema)
    if args.json:
        print(json.dumps(current, ensure_ascii=False, indent=2))
        return 0
    if args.write:
        MANIFEST.parent.mkdir(parents=True, exist_ok=True)
        MANIFEST.write_text(json.dumps(current, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
        print(f"[OK] 已更新 {MANIFEST.relative_to(REPO_ROOT)}: {current['sha256']}")
        return 0
    if not MANIFEST.is_file():
        print(f"[DRIFT] 缺少 {MANIFEST.relative_to(REPO_ROOT)}")
        return 1
    existing = json.loads(MANIFEST.read_text(encoding="utf-8"))
    if existing != current:
        print("[DRIFT] Schema 或清单已变化；复核后运行 scripts/check_contract_schema.py --write")
        print(f"  expected sha256={existing.get('sha256')}")
        print(f"  actual   sha256={current['sha256']}")
        return 1
    print(f"[OK] Schema 契约指纹一致: {current['sha256']}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
