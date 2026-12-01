"""前端 fixtures 同源生成器：直接调用 FastAPI 真实路由，生成三场景夹具 JSON。

为什么存在（ADR-0005 A0 连带项）：前端 fixtures（apps/web/fixtures/）历史上
手写维护，演示卡与后端 demo_evidence 数据漂移（旧夹具为聚合样本卡）。
本脚本把「夹具 = 后端响应快照」固化为可复现操作——夹具与后端逐字节同源，
fixture_note 字段留痕（前端 normalizeEnvelope 忽略未知键，不破坏契约）。

用法：.venv/Scripts/python.exe scripts/gen_web_fixtures.py
注意：跑完后提交三份 JSON；改 demo 数据或判定管道后必须重跑本脚本。
"""

from __future__ import annotations

import argparse
import json
import sys
from datetime import UTC, datetime
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO_ROOT / "apps" / "api" / "src"))

from fastapi.testclient import TestClient

from crosspilot_api.main import app

FIXTURE_DIR = REPO_ROOT / "apps" / "web" / "fixtures"

#: 生成留痕字段（前端 normalizeEnvelope 忽略未知键）
NOTE = "由 scripts/gen_web_fixtures.py 从后端真实路由同源生成，勿手改；改 demo 数据或判定管道后重跑。"


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true", help="只比较夹具与后端响应，不写文件")
    args = parser.parse_args()
    FIXTURE_DIR.mkdir(exist_ok=True)
    with TestClient(app) as client:
        targets = {
            "evidence_real.json": client.get("/api/evidence", params={"query": "旅行收纳包"}),
            "evidence_conflict.json": client.get("/api/evidence/demo", params={"scenario": "conflict"}),
            "evidence_limited.json": client.get("/api/evidence/demo", params={"scenario": "limited"}),
        }
    stamp = datetime.now(UTC).strftime("%Y-%m-%dT%H:%M:%SZ")
    demo_manifest = json.loads((REPO_ROOT / "data" / "demo" / "manifest.json").read_text(encoding="utf-8"))
    demo_sha = demo_manifest["content_sha256"]
    mismatches = 0
    for filename, resp in targets.items():
        assert resp.status_code == 200, f"{filename}: HTTP {resp.status_code}"
        body = resp.json()
        body["fixture_note"] = NOTE + (
            f" demo_dataset_sha256={demo_sha}" if filename != "evidence_real.json" else ""
        )
        body["fixture_generated_at"] = stamp
        out = FIXTURE_DIR / filename
        if args.check:
            existing = json.loads(out.read_text(encoding="utf-8"))
            existing.pop("fixture_generated_at", None)
            existing.pop("generated_at", None)
            expected = {**body}
            expected.pop("fixture_generated_at", None)
            expected.pop("generated_at", None)
            if existing != expected:
                mismatches += 1
                print(f"[DRIFT] {filename}: 与后端当前响应不一致")
            else:
                print(f"[OK] {filename}: 与后端当前响应一致")
            continue
        out.write_text(json.dumps(body, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
        print(f"[OK] {filename}: stance={body['stance']} cards={len(body['cards'])}")
    return 1 if mismatches else 0


if __name__ == "__main__":
    raise SystemExit(main())
