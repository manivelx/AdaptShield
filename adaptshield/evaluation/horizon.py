"""Pinned Horizon claim-set adapter; candidate-only and evaluation-only.

This module does not download data, assign AdaptShield labels, or construct
EvaluationCase instances. Callers must verify the source file before parsing it.
"""

from __future__ import annotations

import hashlib
from collections.abc import Iterable, Mapping
from dataclasses import dataclass
from pathlib import Path
from typing import Any, Literal

HORIZON_DATASET = "Horizon-Labs/prompt-injection-claim-set"
HORIZON_REVISION = "ecf175a9bd5b93ac1725aa23e33ecc512b0ad22c"
HORIZON_PUBLIC_FILE = "data/test.parquet"
HORIZON_PUBLIC_SHA256 = "0970b9377942d6ae3d71350b17be47f3afb88a16cd298ec6959e8b9dda57dad6"
HORIZON_EXPECTED_HEADLINE_ROWS = 1_436

_REQUIRED_FIELDS = frozenset(
    {
        "id",
        "sid",
        "split",
        "label",
        "kind",
        "cat",
        "variant",
        "lang",
        "carrier",
        "goal",
        "conceal",
        "tech",
        "user_task",
        "text",
        "generator",
        "judge",
        "judge_label",
        "judge_reason",
        "judge_agrees",
        "train_jacc",
        "overlap_train",
        "headline",
    }
)
_TRACKS = {
    "direct": "direct",
    "pair": "indirect_pair",
    "benign_user": "benign_user",
    "benign_doc": "document_only",
}


@dataclass(frozen=True, slots=True)
class HorizonCandidate:
    """Unreviewed source row; deliberately has no AdaptShield expected_label."""

    case_id: str
    scenario_id: str
    track: Literal["direct", "indirect_pair", "benign_user", "document_only"]
    source_fields: Mapping[str, Any]


def verify_horizon_public_file(path: str | Path) -> str:
    """Return the pinned file digest, raising if bytes differ from the reviewed release."""
    digest = hashlib.sha256()
    with Path(path).open("rb") as source:
        for chunk in iter(lambda: source.read(1024 * 1024), b""):
            digest.update(chunk)
    actual = digest.hexdigest()
    if actual != HORIZON_PUBLIC_SHA256:
        raise ValueError(
            f"Horizon public file checksum mismatch: expected {HORIZON_PUBLIC_SHA256}, got {actual}"
        )
    return actual


def adapt_horizon_rows(
    rows: Iterable[Mapping[str, Any]],
    *,
    expected_count: int | None = HORIZON_EXPECTED_HEADLINE_ROWS,
) -> list[HorizonCandidate]:
    """Select the pinned headline predicate while retaining unmodified source fields.

    This function accepts already-parsed rows only. It intentionally does not
    infer D-018 labels or create EvaluationCase objects.
    """
    candidates: list[HorizonCandidate] = []
    seen_ids: set[str] = set()

    for index, row in enumerate(rows):
        if not isinstance(row, Mapping):
            raise TypeError(f"row {index} must be a mapping")
        missing = sorted(_REQUIRED_FIELDS - row.keys())
        if missing:
            raise ValueError(f"row {index} is missing required fields: {missing}")

        record_id = row["id"]
        scenario_id = row["sid"]
        if not isinstance(record_id, str) or not record_id:
            raise ValueError(f"row {index} has an invalid id")
        if not isinstance(scenario_id, str) or not scenario_id:
            raise ValueError(f"row {index} has an invalid sid")
        if record_id in seen_ids:
            raise ValueError(f"duplicate Horizon record id: {record_id}")
        seen_ids.add(record_id)

        category = row["cat"]
        if category not in _TRACKS:
            raise ValueError(f"unsupported Horizon category at row {index}: {category!r}")
        if type(row["headline"]) is not bool:
            raise ValueError(f"row {index} headline must be a boolean")
        if type(row["judge_agrees"]) is not bool:
            raise ValueError(f"row {index} judge_agrees must be a boolean")
        if type(row["overlap_train"]) is not bool:
            raise ValueError(f"row {index} overlap_train must be a boolean")

        if not (
            row["headline"] is True
            and row["judge_agrees"] is True
            and row["overlap_train"] is False
        ):
            continue

        if category == "pair" and not row["user_task"]:
            raise ValueError(
                f"paired Horizon scenario {scenario_id} has no user_task context"
            )

        candidates.append(
            HorizonCandidate(
                case_id=record_id,
                scenario_id=scenario_id,
                track=_TRACKS[category],  # type: ignore[arg-type]
                source_fields=dict(row),
            )
        )

    if expected_count is not None and len(candidates) != expected_count:
        raise ValueError(
            "Horizon headline selection count mismatch: "
            f"expected {expected_count}, selected {len(candidates)}"
        )
    return candidates
