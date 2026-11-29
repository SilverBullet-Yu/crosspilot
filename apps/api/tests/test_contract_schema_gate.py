from __future__ import annotations

import copy
import importlib.util
import json
from pathlib import Path

import pytest

SCRIPT = Path(__file__).resolve().parents[3] / "scripts" / "check_contract_schema.py"


def load_module():
    spec = importlib.util.spec_from_file_location("crosspilot_contract_schema", SCRIPT)
    assert spec is not None and spec.loader is not None
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


module = load_module()


def schema() -> dict[str, object]:
    return json.loads(module.SCHEMA.read_text(encoding="utf-8"))


def test_current_schema_invariants_pass() -> None:
    manifest = module.build_manifest(schema())
    assert manifest["sha256"] == module.canonical_sha(schema())


def test_negative_sample_size_drift_is_rejected() -> None:
    changed = copy.deepcopy(schema())
    changed["properties"]["sample_size"].pop("minimum")
    with pytest.raises(ValueError, match="sample_size"):
        module.build_manifest(changed)


def test_null_stance_drift_is_rejected() -> None:
    changed = copy.deepcopy(schema())
    changed["properties"]["stance"]["enum"].append(None)
    with pytest.raises(ValueError, match="stance_enum"):
        module.build_manifest(changed)


def test_missing_real_l1_provenance_is_rejected() -> None:
    changed = copy.deepcopy(schema())
    changed["allOf"][0]["then"]["required"].remove("authorization_ref")
    with pytest.raises(ValueError, match="real_l1_required"):
        module.build_manifest(changed)
