from __future__ import annotations

import importlib.util
import json
import sys
from pathlib import Path

SCRIPT = (
    Path(__file__).resolve().parents[3]
    / "data" / "sources" / "_scripts" / "validate_sources.py"
)


def _load_module():
    spec = importlib.util.spec_from_file_location("crosspilot_validate_sources", SCRIPT)
    assert spec is not None and spec.loader is not None
    sys.path.insert(0, str(SCRIPT.parent))
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


module = _load_module()


def _source(tmp_path: Path, tier: str) -> Path:
    source = tmp_path / "amazon_reviews_2023"
    source.mkdir()
    (source / "README.md").write_text("测试来源", encoding="utf-8")
    (source / "main.csv").write_text("text\ngold_stance\nhello\nsupport\n", encoding="utf-8")
    (source / "provenance.csv").write_text("url,sha256\nhttps://example.com,a\n", encoding="utf-8")
    (source / "manifest.json").write_text(json.dumps({
        "source": "amazon_reviews_2023",
        "tier": tier,
        "license": "Apache-2.0",
        "requires_credential": False,
        "window_start": "2021-01-01",
        "window_end": "2026-12-31",
    }), encoding="utf-8")
    return source


def test_manifest_tier_must_match_registry(tmp_path: Path) -> None:
    errors = module.check(_source(tmp_path, "L3"))
    assert any("manifest tier" in error and "REGISTRY" in error for error in errors)


def test_manifest_tier_matching_registry_passes(tmp_path: Path) -> None:
    assert module.check(_source(tmp_path, "L1")) == []
