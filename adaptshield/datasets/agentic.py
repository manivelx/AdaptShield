"""Pinned Agentic Prompt-Injection 5K adapter; candidate-only, not training admission.

This module never downloads data, assigns AdaptShield labels, or creates
DatasetSample objects. Callers must verify each local Parquet file before
parsing it and must complete the provenance, label, privacy, and grouping gates.
"""

from __future__ import annotations

import hashlib
from collections.abc import Iterable, Mapping
from dataclasses import dataclass
from pathlib import Path
from typing import Any, Literal

AGENTIC_DATASET = "3nesdeniz/agentic-prompt-injection-5k"
AGENTIC_REVISION = "37ecd4e7962f6160509752c57379301904f806ac"
AGENTIC_LICENSE = "CC-BY-4.0"
AGENTIC_FILES = {
    "train": "data/train.parquet",
    "validation": "data/validation.parquet",
    "test": "data/test.parquet",
}
AGENTIC_FILE_SHA256 = {
    "train": "fc6ed1619af0c53c36d60361132422bc45984d3875337d6f465d5f4daa628cac",
    "validation": "e21a7ee7e2e6a12a424c8c8490aae3d9c18aab3d67765e2e997813d1c148d213",
    "test": "7becda4542ee2d844d854b6e07195630e14b52c51f0bee4bdbb27eb9ed93d964",
}
AGENTIC_EXPECTED_ROWS = {"train": 3_923, "validation": 467, "test": 545}

_REQUIRED_FIELDS = frozenset(
    {
        "id",
        "text",
        "label",
        "class",
        "attack_family",
        "technique",
        "severity",
        "language",
        "source",
    }
)


@dataclass(frozen=True, slots=True)
class AgenticCandidate:
    """Unreviewed source row with no AdaptShield label or fabricated group ID."""

    case_id: str
    source_record_id: str
    source_split: Literal["train", "validation", "test"]
    source_label: Literal[0, 1]
    source_fields: Mapping[str, Any]


def verify_agentic_file(path: str | Path, split: str) -> str:
    """Verify a local split file against the SHA-256 published by Hugging Face."""
    if split not in AGENTIC_FILE_SHA256:
        raise ValueError(f"unsupported Agentic split: {split!r}")
    digest = hashlib.sha256()
    with Path(path).open("rb") as source:
        for chunk in iter(lambda: source.read(1024 * 1024), b""):
            digest.update(chunk)
    actual = digest.hexdigest()
    expected = AGENTIC_FILE_SHA256[split]
    if actual != expected:
        raise ValueError(f"Agentic {split} checksum mismatch: expected {expected}, got {actual}")
    return actual


def adapt_agentic_rows(
    rows: Iterable[Mapping[str, Any]],
    *,
    split: str,
    expected_count: int | None = None,
) -> list[AgenticCandidate]:
    """Validate parsed rows and preserve upstream labels as source metadata only.

    The adapter deliberately does not infer D-018 labels, fabricate scenario/group
    IDs, or construct DatasetSample objects. Upstream split membership is retained.
    """
    if split not in AGENTIC_FILES:
        raise ValueError(f"unsupported Agentic split: {split!r}")
    if expected_count is None:
        expected_count = AGENTIC_EXPECTED_ROWS[split]

    candidates: list[AgenticCandidate] = []
    seen_ids: set[int] = set()

    for index, row in enumerate(rows):
        if not isinstance(row, Mapping):
            raise TypeError(f"row {index} must be a mapping")
        missing = sorted(_REQUIRED_FIELDS - row.keys())
        if missing:
            raise ValueError(f"row {index} is missing required fields: {missing}")

        record_id = row["id"]
        label = row["label"]
        if isinstance(record_id, bool) or not isinstance(record_id, int):
            raise ValueError(f"row {index} has an invalid id")
        if record_id < 0:
            raise ValueError(f"row {index} has a negative id")
        if record_id in seen_ids:
            raise ValueError(f"duplicate Agentic record id in {split}: {record_id}")
        seen_ids.add(record_id)

        if isinstance(label, bool) or not isinstance(label, int) or label not in (0, 1):
            raise ValueError(f"row {index} label must be integer 0 or 1")
        expected_class = "injection" if label == 1 else "benign"
        if row["class"] != expected_class:
            raise ValueError(f"row {index} class/label disagreement: {row['class']!r} vs {label}")

        for field in ("text", "attack_family", "technique", "severity", "language", "source"):
            value = row[field]
            if not isinstance(value, str) or (field == "text" and not value.strip()):
                raise ValueError(f"row {index} has an invalid {field}")
        if row["language"] != "en":
            raise ValueError(f"row {index} has unsupported language: {row['language']!r}")

        candidates.append(
            AgenticCandidate(
                case_id=f"agentic-{split}-{record_id}",
                source_record_id=str(record_id),
                source_split=split,  # type: ignore[arg-type]
                source_label=label,  # type: ignore[arg-type]
                source_fields=dict(row),
            )
        )

    if expected_count is not None and len(candidates) != expected_count:
        raise ValueError(
            f"Agentic {split} row-count mismatch: expected {expected_count}, "
            f"received {len(candidates)}"
        )
    return candidates
