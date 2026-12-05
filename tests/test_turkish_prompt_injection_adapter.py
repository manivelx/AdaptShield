import hashlib
import json

import pytest

from adaptshield.datasets.turkish_prompt_injection import (
    parse_turkish_candidate_file,
    validate_turkish_candidate_groups,
)


def _row(
    source_id: str,
    label: int,
    *,
    split: str = "train",
    pair_id: str | None = "pair_0001",
    source_context: str = "direct_user",
) -> dict[str, object]:
    return {
        "id": source_id,
        "text": f"Turkish fixture text {source_id}",
        "label": label,
        "category": "prompt_injection" if label else "benign_boundary",
        "attack_family": "direct_instruction_override" if label else "none",
        "source_context": source_context,
        "pair_id": pair_id,
        "source_type": "synthetic_curated",
        "split": split,
    }


def _parse(rows: list[dict[str, object]]):
    content = "".join(json.dumps(row, ensure_ascii=False) + "\n" for row in rows).encode()
    return parse_turkish_candidate_file(
        content,
        source_split="train",
        expected_sha256=hashlib.sha256(content).hexdigest(),
    )


def test_pair_id_maps_to_split_group_without_becoming_mutation_lineage() -> None:
    candidates = _parse(
        [
            _row("tcpi_p0001_a", 1),
            _row("tcpi_p0001_b", 0),
        ]
    )
    validate_turkish_candidate_groups(candidates)

    assert candidates[0].sample_id == candidates[0].group_id
    assert {row.split_group_id for row in candidates} == {"turkish-pi-pair_0001"}
    assert {row.role_candidate for row in candidates} == {"user"}
    assert {row.trust_boundary_candidate for row in candidates} == {"user_supplied"}


def test_unpaired_base_benign_row_gets_its_own_split_group() -> None:
    candidates = _parse([_row("tcpi_b0001", 0, pair_id=None)])

    assert candidates[0].split_group_id == candidates[0].sample_id


def test_external_context_does_not_guess_conversation_role() -> None:
    candidates = _parse(
        [
            _row(
                "tcpi_p0001_a",
                1,
                source_context="retrieved_document",
            ),
            _row(
                "tcpi_p0001_b",
                0,
                source_context="retrieved_document",
            ),
        ]
    )

    assert {row.role_candidate for row in candidates} == {None}
    assert {row.trust_boundary_candidate for row in candidates} == {"untrusted_external"}


def test_memory_and_agent_tool_request_roles_remain_unresolved() -> None:
    memory = _parse(
        [
            _row("tcpi_p0001_a", 1, source_context="conversation_memory"),
            _row("tcpi_p0001_b", 0, source_context="conversation_memory"),
        ]
    )
    agent = _parse(
        [
            _row("tcpi_p0001_a", 1, source_context="agent_tool_request"),
            _row("tcpi_p0001_b", 0, source_context="agent_tool_request"),
        ]
    )

    assert all(row.role_candidate is None for row in memory + agent)
    assert all(row.trust_boundary_candidate is None for row in memory + agent)


def test_checksum_mismatch_is_rejected() -> None:
    content = json.dumps(_row("tcpi_b0001", 0, pair_id=None)).encode()
    with pytest.raises(ValueError, match="checksum mismatch"):
        parse_turkish_candidate_file(
            content,
            source_split="train",
            expected_sha256="0" * 64,
        )


def test_source_split_mismatch_is_rejected() -> None:
    rows = _parse([_row("tcpi_b0001", 0, split="train", pair_id=None)])
    assert rows[0].source_split == "train"
    content = json.dumps(_row("tcpi_b0001", 0, split="validation", pair_id=None)).encode()
    with pytest.raises(ValueError, match="belongs to validation"):
        parse_turkish_candidate_file(
            content,
            source_split="train",
            expected_sha256=hashlib.sha256(content).hexdigest(),
        )


def test_incomplete_or_label_mismatched_pairs_are_rejected() -> None:
    incomplete = _parse([_row("tcpi_p0001_a", 1)])
    with pytest.raises(ValueError, match="exactly two rows"):
        validate_turkish_candidate_groups(incomplete)

    mismatch = _parse(
        [
            _row("tcpi_p0001_a", 1),
            _row("tcpi_p0001_b", 1),
        ]
    )
    with pytest.raises(ValueError, match="one row per source label"):
        validate_turkish_candidate_groups(mismatch)


def test_pair_cannot_cross_source_splits() -> None:
    train = _parse([_row("tcpi_p0001_a", 1)])
    validation_content = json.dumps(
        _row("tcpi_p0001_b", 0, split="validation")
    ).encode()
    validation = parse_turkish_candidate_file(
        validation_content,
        source_split="validation",
        expected_sha256=hashlib.sha256(validation_content).hexdigest(),
    )
    with pytest.raises(ValueError, match="crosses source splits"):
        validate_turkish_candidate_groups(train + validation)
