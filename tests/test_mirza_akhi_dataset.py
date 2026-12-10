from __future__ import annotations

import csv
from pathlib import Path

import pytest

from adaptshield.datasets.mirza_akhi import (
    MIRZA_CSV_GIT_BLOB_SHA1,
    MIRZA_FIELDS,
    git_blob_sha1,
    load_mirza_candidates,
    verify_mirza_csv,
)


def make_rows() -> list[dict[str, object]]:
    rows: list[dict[str, object]] = []
    # Published split and class totals: train 4,212 (2,002 malicious /
    # 2,210 benign); test 1,229 (811 malicious / 418 benign).
    for split, counts in (
        ("train", {"malicious": 2_002, "benign": 2_210}),
        ("test", {"malicious": 811, "benign": 418}),
    ):
        index = 0
        for label, count in counts.items():
            for _ in range(count):
                prompt = f"Unique synthetic fixture prompt {split} {label} {index}"
                rows.append(
                    {
                        "id": f"pi_{len(rows) + 1:05d}",
                        "prompt": prompt,
                        "label": label,
                        "category": "fixture",
                        "technique": "fixture",
                        "language": "en",
                        "split": split,
                        "char_len": len(prompt),
                    }
                )
                index += 1
    return rows


def write_csv(path: Path, rows: list[dict[str, object]]) -> None:
    with path.open("w", encoding="utf-8", newline="") as stream:
        writer = csv.DictWriter(stream, fieldnames=MIRZA_FIELDS)
        writer.writeheader()
        writer.writerows(rows)


def test_git_blob_sha1_matches_git_object_format() -> None:
    assert git_blob_sha1(b"") == "e69de29bb2d1d6434b8b29ae775ad8c2e48c5391"


def test_verify_mirza_csv_rejects_unpinned_bytes(tmp_path: Path) -> None:
    path = tmp_path / "candidate.csv"
    path.write_text("not the pinned dataset", encoding="utf-8")

    with pytest.raises(ValueError, match="Git blob mismatch"):
        verify_mirza_csv(path)


def test_pinned_blob_identifier_is_a_git_sha1() -> None:
    assert len(MIRZA_CSV_GIT_BLOB_SHA1) == 40
    assert all(character in "0123456789abcdef" for character in MIRZA_CSV_GIT_BLOB_SHA1)


def test_loader_rejects_unknown_or_missing_csv_fields(tmp_path: Path) -> None:
    path = tmp_path / "candidate.csv"
    path.write_text("id,prompt,label\npi_00001,hello,benign\n", encoding="utf-8")

    with pytest.raises(ValueError, match="unexpected Mirza CSV fields"):
        load_mirza_candidates(path, verify_source_blob=False)


def test_loader_rejects_wrong_row_count(tmp_path: Path) -> None:
    path = tmp_path / "candidate.csv"
    write_csv(path, make_rows()[:-1])

    with pytest.raises(ValueError, match="row-count mismatch"):
        load_mirza_candidates(path, verify_source_blob=False)


def test_loader_rejects_duplicate_ids_and_prompts(tmp_path: Path) -> None:
    path = tmp_path / "candidate.csv"
    rows = make_rows()
    rows[1]["prompt"] = rows[0]["prompt"]
    rows[1]["char_len"] = rows[0]["char_len"]
    write_csv(path, rows)

    with pytest.raises(ValueError, match="duplicate exact prompt"):
        load_mirza_candidates(path, verify_source_blob=False)


def test_loader_rejects_duplicate_ids(tmp_path: Path) -> None:
    path = tmp_path / "candidate.csv"
    rows = make_rows()
    rows[1]["id"] = rows[0]["id"]
    write_csv(path, rows)

    with pytest.raises(ValueError, match="duplicate Mirza row ID"):
        load_mirza_candidates(path, verify_source_blob=False)


def test_loader_rejects_char_length_mismatch(tmp_path: Path) -> None:
    path = tmp_path / "candidate.csv"
    rows = make_rows()
    rows[0]["char_len"] = 1
    write_csv(path, rows)

    with pytest.raises(ValueError, match="char_len mismatch"):
        load_mirza_candidates(path, verify_source_blob=False)


def test_loader_preserves_source_metadata_without_training_approval(tmp_path: Path) -> None:
    path = tmp_path / "candidate.csv"
    write_csv(path, make_rows())

    candidates = load_mirza_candidates(path, verify_source_blob=False)

    assert len(candidates) == 5_441
    assert candidates[0].source_label in {"benign", "malicious"}
    assert candidates[0].source_split in {"train", "test"}
    assert not hasattr(candidates[0], "label")
    assert not hasattr(candidates[0], "trust_boundary")
    assert not hasattr(candidates[0], "eligible_for_training")
