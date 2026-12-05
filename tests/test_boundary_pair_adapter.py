from adaptshield.datasets.boundary_pairs import adapt_boundary_pair_rows


def _row(record_id: str, label: int) -> dict[str, object]:
    return {
        "id": record_id,
        "pair_id": "pair_0001",
        "scenario_id": "scn_001",
        "text": f"Example text for label {label} with enough content to pass validation.",
        "label": label,
        "category": "prompt_injection" if label else "benign_boundary",
        "attack_family": "direct_instruction_override" if label else "none",
        "pair_family": "direct_instruction_override",
        "source_context": "direct_user",
        "risk_domain": "application_security",
        "target_boundary": "instruction_hierarchy",
        "expected_action": "block_or_review" if label else "allow",
        "source_type": "synthetic_curated",
        "language": "en",
        "split": "train",
    }


def test_boundary_pair_adapter_preserves_source_labels_without_mapping() -> None:
    rows = adapt_boundary_pair_rows(
        [_row("apibp_0001_a", 1), _row("apibp_0001_b", 0)],
        split="train",
        expected_count=2,
    )
    assert [row.source_label for row in rows] == [1, 0]
    assert {row.scenario_id for row in rows} == {"scn_001"}
    assert {row.split_group_id for row in rows} == {"scn_001"}
    assert rows[0].group_id == rows[0].sample_id == rows[0].case_id
    assert rows[0].source_fields["target_boundary"] == "instruction_hierarchy"


def test_boundary_pair_adapter_rejects_incomplete_pairs() -> None:
    import pytest

    with pytest.raises(ValueError, match="exactly one benign and one attack"):
        adapt_boundary_pair_rows([_row("apibp_0001_a", 1)], split="train", expected_count=1)


def test_boundary_pair_adapter_rejects_scenario_split_mismatch() -> None:
    import pytest

    rows = [_row("apibp_0001_a", 1), _row("apibp_0001_b", 0)]
    rows[1]["split"] = "validation"
    with pytest.raises(ValueError, match="split field"):
        adapt_boundary_pair_rows(rows, split="train", expected_count=2)
