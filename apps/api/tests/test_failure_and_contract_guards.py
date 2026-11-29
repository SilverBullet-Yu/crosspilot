from __future__ import annotations

import pytest
from pydantic import ValidationError

from crosspilot_api.routers.evidence import DecisionOut, EvidenceCardOut


def test_decision_output_rejects_negative_counts() -> None:
    payload = {
        "state": "insufficient",
        "gate_status": "below_minimum",
        "support_interval": None,
        "oppose_interval": None,
        "n_total": -1,
        "n_l1": 0,
        "n_polarized": 0,
        "n_insufficient": 0,
        "dedup_clusters": 0,
        "dedup_duplicated": 0,
        "power_note": "",
        "inference_note": "",
    }
    with pytest.raises(ValidationError):
        DecisionOut.model_validate(payload)


def test_card_output_rejects_negative_sample_size() -> None:
    with pytest.raises(ValidationError):
        EvidenceCardOut(
            excerpt="text",
            source_url="https://example.com",
            language="de",
            published_on="2026-01-01",
            level="L1",
            sample_size=-1,
            stance="support",
            is_demo_data=True,
        )
