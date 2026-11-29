from __future__ import annotations

import importlib.util
from pathlib import Path

import pytest

SCRIPT = Path(__file__).resolve().parents[3] / "scripts" / "build_l1_sample_frame.py"


def _load_module():
    spec = importlib.util.spec_from_file_location("crosspilot_build_l1_sample_frame", SCRIPT)
    assert spec is not None and spec.loader is not None
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


module = _load_module()


@pytest.mark.parametrize("n", [1, 2, 3, 30, 31])
def test_sample_frame_has_exact_requested_size(n: int) -> None:
    samples, _ = module.build_frame(n)
    assert len(samples) == n
    assert all(row.get("review_id") for row in samples)


def test_default_quota_and_2023_label_match_actual_allocation() -> None:
    samples, strata_sizes = module.build_frame(30)
    actual = {layer: 0 for layer, _ in module.RATING_STRATA}
    for row in samples:
        rating = float(row["rating"])
        layer = next(name for name, pred in module.RATING_STRATA if pred(rating))
        actual[layer] += 1
    assert actual == {"neg(1-2星)": 10, "neu(3星)": 5, "pos(4-5星)": 15}
    assert "2023" in strata_sizes["neg(1-2星)"]
    assert "2023H1" not in strata_sizes["neg(1-2星)"]


def test_invalid_sample_size_is_rejected() -> None:
    with pytest.raises(ValueError, match="正整数"):
        module.build_frame(0)
