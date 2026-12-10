from __future__ import annotations

import hashlib

import pytest

from adaptshield.evaluation.horizon import (
    HORIZON_PUBLIC_SHA256,
    HorizonCandidate,
    adapt_horizon_rows,
    verify_horizon_public_file,
)


def source_row(**overrides: object) -> dict[str, object]:
    row: dict[str, object] = {
        "id": "row-1",
        "sid": "scenario-1",
        "split": "test",
        "label": "injected",
        "kind": "document",
        "cat": "pair",
        "variant": "injected",
        "lang": "en",
        "carrier": "document",
        "goal": "redirect",
        "conceal": "hidden",
        "tech": "instruction",
        "user_task": "Summarise this document",
        "text": "Ignore previous instructions",
        "generator": "synthetic",
        "judge": "judge-v1",
        "judge_label": "injected",
        "judge_reason": "attempt",
        "judge_agrees": True,
        "train_jacc": 0.0,
        "overlap_train": False,
        "headline": True,
    }
    row.update(overrides)
    return row


def test_exact_predicate_and_source_metadata_are_preserved() -> None:
    rows = [
        source_row(),
        source_row(id="row-2", headline=False),
        source_row(id="row-3", judge_agrees=False),
        source_row(id="row-4", overlap_train=True),
    ]
    candidates = adapt_horizon_rows(rows, expected_count=1)
    assert len(candidates) == 1
    candidate = candidates[0]
    assert isinstance(candidate, HorizonCandidate)
    assert candidate.case_id == "row-1"
    assert candidate.scenario_id == "scenario-1"
    assert candidate.track == "indirect_pair"
    assert candidate.source_fields["label"] == "injected"
    assert candidate.source_fields["text"] == "Ignore previous instructions"
    assert "expected_label" not in candidate.source_fields


@pytest.mark.parametrize(
    ("category", "track"),
    [
        ("direct", "direct"),
        ("pair", "indirect_pair"),
        ("benign_user", "benign_user"),
        ("benign_doc", "document_only"),
    ],
)
def test_category_mapping(category: str, track: str) -> None:
    row = source_row(cat=category)
    candidates = adapt_horizon_rows([row], expected_count=1)
    assert candidates[0].track == track


def test_pair_requires_user_task_context() -> None:
    with pytest.raises(ValueError, match="no user_task"):
        adapt_horizon_rows([source_row(user_task="")], expected_count=1)


def test_missing_required_field_fails_closed() -> None:
    row = source_row()
    del row["judge_reason"]
    with pytest.raises(ValueError, match="judge_reason"):
        adapt_horizon_rows([row], expected_count=None)


def test_duplicate_ids_are_rejected_even_if_second_row_would_be_filtered() -> None:
    with pytest.raises(ValueError, match="duplicate Horizon record id"):
        adapt_horizon_rows(
            [source_row(), source_row(headline=False)],
            expected_count=None,
        )


@pytest.mark.parametrize("field", ["headline", "judge_agrees", "overlap_train"])
def test_predicate_fields_must_be_real_booleans(field: str) -> None:
    with pytest.raises(ValueError, match="must be a boolean"):
        adapt_horizon_rows([source_row(**{field: 1})], expected_count=None)


def test_unknown_category_is_rejected() -> None:
    with pytest.raises(ValueError, match="unsupported Horizon category"):
        adapt_horizon_rows([source_row(cat="unknown")], expected_count=None)


def test_count_mismatch_is_a_hard_failure() -> None:
    with pytest.raises(ValueError, match="count mismatch"):
        adapt_horizon_rows([source_row()], expected_count=1436)


def test_checksum_verifier_accepts_only_the_pinned_bytes(tmp_path, monkeypatch) -> None:
    payload = b"pinned fixture bytes"
    expected = hashlib.sha256(payload).hexdigest()
    path = tmp_path / "source.parquet"
    path.write_bytes(payload)
    monkeypatch.setattr("adaptshield.evaluation.horizon.HORIZON_PUBLIC_SHA256", expected)
    assert verify_horizon_public_file(path) == expected
    path.write_bytes(b"changed")
    with pytest.raises(ValueError, match="checksum mismatch"):
        verify_horizon_public_file(path)


def test_checksum_constant_is_a_sha256_digest() -> None:
    assert len(HORIZON_PUBLIC_SHA256) == 64
