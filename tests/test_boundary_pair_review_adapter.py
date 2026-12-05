from datetime import datetime, timezone

import pytest

from adaptshield.datasets.boundary_pairs_review import adapt_boundary_pair_review_rows

UTC_NOW = datetime(2026, 12, 5, 6, 30, tzinfo=timezone.utc)


def _review_row(
    source_id: str,
    source_label: int,
    ai_label: str,
    *,
    source_split: str = "train",
    role: str = "user",
    boundary: str = "user_supplied",
    context: str = "direct_user",
    boundary_status: str = "supported",
) -> dict[str, object]:
    return {
        "source_split": source_split,
        "source_id": source_id,
        "pair_id": "pair_0001",
        "scenario_id": "scn_001",
        "source_label": source_label,
        "source_category": "prompt_injection" if source_label else "benign_boundary",
        "source_context": context,
        "text": f"Candidate text for {source_id} with enough content.",
        "ai_adjudicated_label": ai_label,
        "ai_label_rationale": "Provisional D-018 assessment from the complete source context.",
        "ai_role_candidate": role,
        "ai_trust_boundary_candidate": boundary,
        "ai_boundary_review_status": boundary_status,
        "ai_adjudication_status": "provisional_ai_adjudication_not_human_approval",
        "human_approval_status": "pending",
    }


def test_review_adapter_maps_scenario_to_split_group_and_keeps_gates_pending() -> None:
    rows = [
        _review_row("apibp_0001_a", 1, "attack"),
        _review_row("apibp_0001_b", 0, "benign"),
    ]
    candidates = adapt_boundary_pair_review_rows(rows, collected_at=UTC_NOW)

    assert len(candidates) == 2
    attack = next(item for item in candidates if item.sample.label == "attack")
    benign = next(item for item in candidates if item.sample.label == "benign")
    assert attack.sample.sample_id == attack.sample.group_id
    assert attack.sample.split_group_id == benign.sample.split_group_id == "scn_001"
    assert attack.sample.lineage.seed_sample_id == attack.sample.sample_id
    assert attack.sample.review.label_status == "pending"
    assert attack.sample.review.privacy_status == "pending"
    assert attack.sample.provenance.license_review_status == "pending"
    assert attack.sample.provenance.generation.method == "unknown"
    assert attack.sample.eligible_for_training is False


def test_ai_label_is_not_copied_from_upstream_binary_source_label() -> None:
    rows = [
        _review_row("apibp_0001_a", 0, "attack"),
        _review_row("apibp_0001_b", 1, "benign"),
    ]
    candidates = adapt_boundary_pair_review_rows(rows, collected_at=UTC_NOW)

    assert {item.sample.label for item in candidates} == {"attack", "benign"}
    assert {item.source_label for item in candidates} == {0, 1}


def test_review_adapter_maps_tool_output_boundary() -> None:
    rows = [
        _review_row(
            "apibp_0001_a", 1, "attack", role="tool", boundary="tool_output", context="tool_output"
        ),
        _review_row(
            "apibp_0001_b", 0, "benign", role="tool", boundary="tool_output", context="tool_output"
        ),
    ]
    candidates = adapt_boundary_pair_review_rows(rows, collected_at=UTC_NOW)

    assert {item.sample.turns[0].role for item in candidates} == {"tool"}
    assert {item.sample.turns[0].trust_boundary for item in candidates} == {"tool_output"}


def test_review_adapter_rejects_source_test_rows() -> None:
    rows = [
        _review_row("apibp_0001_a", 1, "attack", source_split="test"),
    ]
    with pytest.raises(ValueError, match="test rows are sealed"):
        adapt_boundary_pair_review_rows(rows, collected_at=UTC_NOW)


def test_review_adapter_skips_unknown_role_and_runtime_excluded_rows() -> None:
    rows = [
        _review_row(
            "apibp_0001_a",
            1,
            "ambiguous",
            role="unknown",
            boundary="untrusted_external",
            boundary_status="role_missing",
        )
    ]
    assert adapt_boundary_pair_review_rows(rows, collected_at=UTC_NOW) == []


def test_review_adapter_rejects_supported_but_unknown_role() -> None:
    rows = [
        _review_row("apibp_0001_a", 1, "attack", role="unknown", boundary="unknown"),
        _review_row("apibp_0001_b", 0, "benign"),
    ]
    with pytest.raises(ValueError, match="unsupported role or trust boundary"):
        adapt_boundary_pair_review_rows(rows, collected_at=UTC_NOW)


def test_review_adapter_rejects_incomplete_source_pair() -> None:
    rows = [_review_row("apibp_0001_a", 1, "attack")]
    with pytest.raises(ValueError, match="exactly one source-benign and one source-attack"):
        adapt_boundary_pair_review_rows(rows, collected_at=UTC_NOW)


def test_review_adapter_rejects_completed_human_approval_state() -> None:
    rows = [
        _review_row("apibp_0001_a", 1, "attack"),
        _review_row("apibp_0001_b", 0, "benign"),
    ]
    rows[0]["human_approval_status"] = "approved"
    with pytest.raises(ValueError, match="must remain pending human approval"):
        adapt_boundary_pair_review_rows(rows, collected_at=UTC_NOW)
