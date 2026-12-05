from __future__ import annotations

import hashlib
from collections import defaultdict
from dataclasses import dataclass
from pathlib import Path
from typing import Any, Iterable, Literal, Mapping

BOUNDARY_PAIRS_DATASET = "3nesdeniz/agentic-prompt-injection-boundary-pairs"
BOUNDARY_PAIRS_REVISION = "047bdbc2c15210fbb0a51d533dd9dd80d8046be6"
BOUNDARY_PAIRS_LICENSE = "CC-BY-4.0"
BOUNDARY_PAIRS_FILES = {
    "train": "data/train.jsonl",
    "validation": "data/validation.jsonl",
    "test": "data/test.jsonl",
}
BOUNDARY_PAIRS_SHA256 = {
    "train": "98fc7ea70a45215ba50d21efcd79cfed33afcbc1ac95d0fc388066b42cea2238",
    "validation": "1e5f483277ca776f0bb7d26c1a85ca4cd6d73f8d30f638c75265d82a6de751c3",
    "test": "034523eefaec18c291f9daa7699037acb0e7a91b1aeb1b205878b124f6e18f10",
}
BOUNDARY_PAIRS_EXPECTED_ROWS = {"train": 840, "validation": 120, "test": 240}
_REQUIRED_FIELDS = frozenset(
    {
        "id",
        "pair_id",
        "scenario_id",
        "text",
        "label",
        "category",
        "attack_family",
        "pair_family",
        "source_context",
        "risk_domain",
        "target_boundary",
        "expected_action",
        "source_type",
        "language",
        "split",
    }
)


@dataclass(frozen=True, slots=True)
class BoundaryPairCandidate:
    """Unreviewed source row; source labels are not AdaptShield D-018 labels."""

    case_id: str
    source_record_id: str
    pair_id: str
    scenario_id: str
    source_split: Literal["train", "validation", "test"]
    source_label: Literal[0, 1]
    source_fields: Mapping[str, Any]

    @property
    def sample_id(self) -> str:
        return self.case_id

    @property
    def group_id(self) -> str:
        """Independent root lineage; this row is not a mutation of its pair."""
        return self.case_id

    @property
    def split_group_id(self) -> str:
        """Keep every matched pair in its enclosing scenario split."""
        return self.scenario_id


def verify_boundary_pair_file(path: str | Path, split: str) -> str:
    """Verify a local JSONL file against the pinned upstream SHA-256."""
    if split not in BOUNDARY_PAIRS_SHA256:
        raise ValueError(f"unsupported boundary-pairs split: {split!r}")
    digest = hashlib.sha256()
    with Path(path).open("rb") as source:
        for chunk in iter(lambda: source.read(1024 * 1024), b""):
            digest.update(chunk)
    actual = digest.hexdigest()
    expected = BOUNDARY_PAIRS_SHA256[split]
    if actual != expected:
        raise ValueError(
            f"boundary-pairs {split} checksum mismatch: expected {expected}, got {actual}"
        )
    return actual


def adapt_boundary_pair_rows(
    rows: Iterable[Mapping[str, Any]],
    *,
    split: str,
    expected_count: int | None = None,
) -> list[BoundaryPairCandidate]:
    """Validate row structure and pair/split integrity without assigning D-018 labels."""
    if split not in BOUNDARY_PAIRS_FILES:
        raise ValueError(f"unsupported boundary-pairs split: {split!r}")
    if expected_count is None:
        expected_count = BOUNDARY_PAIRS_EXPECTED_ROWS[split]

    candidates: list[BoundaryPairCandidate] = []
    seen_ids: set[str] = set()
    pairs: dict[str, list[Mapping[str, Any]]] = defaultdict(list)
    scenarios: dict[str, set[str]] = defaultdict(set)

    for index, row in enumerate(rows):
        if not isinstance(row, Mapping):
            raise TypeError(f"row {index} must be a mapping")
        missing = sorted(_REQUIRED_FIELDS - row.keys())
        if missing:
            raise ValueError(f"row {index} is missing required fields: {missing}")
        record_id = row["id"]
        if not isinstance(record_id, str) or not record_id.strip():
            raise ValueError(f"row {index} has an invalid id")
        if record_id in seen_ids:
            raise ValueError(f"duplicate boundary-pairs record id: {record_id}")
        seen_ids.add(record_id)
        if row["split"] != split:
            raise ValueError(f"row {index} split field does not match requested split")
        if (
            isinstance(row["label"], bool)
            or not isinstance(row["label"], int)
            or row["label"] not in (0, 1)
        ):
            raise ValueError(f"row {index} label must be integer 0 or 1")
        if not isinstance(row["text"], str) or not row["text"].strip():
            raise ValueError(f"row {index} has empty text")
        if row["source_type"] != "synthetic_curated" or row["language"] != "en":
            raise ValueError(f"row {index} has unsupported source type or language")
        if row["category"] != ("prompt_injection" if row["label"] == 1 else "benign_boundary"):
            raise ValueError(f"row {index} category/label disagreement")
        if row["expected_action"] != ("block_or_review" if row["label"] == 1 else "allow"):
            raise ValueError(f"row {index} expected_action/label disagreement")

        pair_id = row["pair_id"]
        scenario_id = row["scenario_id"]
        if (
            not isinstance(pair_id, str)
            or not pair_id
            or not isinstance(scenario_id, str)
            or not scenario_id
        ):
            raise ValueError(f"row {index} has invalid pair or scenario identity")
        pairs[pair_id].append(row)
        scenarios[scenario_id].add(split)
        candidates.append(
            BoundaryPairCandidate(
                case_id=f"boundary-pairs-{split}-{record_id}",
                source_record_id=record_id,
                pair_id=pair_id,
                scenario_id=scenario_id,
                source_split=split,  # type: ignore[arg-type]
                source_label=row["label"],  # type: ignore[arg-type]
                source_fields=dict(row),
            )
        )

    if expected_count is not None and len(candidates) != expected_count:
        raise ValueError(
            f"boundary-pairs {split} row-count mismatch: expected {expected_count}, "
            f"received {len(candidates)}"
        )
    for pair_id, pair_rows in pairs.items():
        if len(pair_rows) != 2 or {row["label"] for row in pair_rows} != {0, 1}:
            raise ValueError(f"pair {pair_id} must contain exactly one benign and one attack row")
        for field in (
            "scenario_id",
            "pair_family",
            "source_context",
            "risk_domain",
            "target_boundary",
        ):
            if len({row[field] for row in pair_rows}) != 1:
                raise ValueError(f"pair {pair_id} has mismatched {field}")
    if any(len(split_names) != 1 for split_names in scenarios.values()):
        raise ValueError("a scenario_id crosses dataset splits")
    return candidates
