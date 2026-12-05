"""D-018 review-candidate export for supported boundary-pairs rows.

This adapter creates D-019-valid but deliberately ineligible candidate records.
It never approves labels, privacy, or licensing and never admits source-test rows.
"""

from __future__ import annotations

from collections import defaultdict
from dataclasses import dataclass
from datetime import datetime
from typing import Any, Iterable, Literal, Mapping

from adaptshield.datasets.boundary_pairs import (
    BOUNDARY_PAIRS_DATASET,
    BOUNDARY_PAIRS_LICENSE,
    BOUNDARY_PAIRS_REVISION,
)
from adaptshield.datasets.schema import DatasetSample

_BOUNDARY_REVIEW_STATUS = "supported"
_AI_ADJUDICATION_STATUS = "provisional_ai_adjudication_not_human_approval"
_ALLOWED_ROLES = {"user": "user", "tool": "tool"}
_ALLOWED_BOUNDARIES = {"user_supplied": "user_supplied", "tool_output": "tool_output"}
_DATASET_URI = f"https://huggingface.co/datasets/{BOUNDARY_PAIRS_DATASET}"
_LICENSE_EVIDENCE_URI = (
    f"{_DATASET_URI}/blob/{BOUNDARY_PAIRS_REVISION}/README.md"
)
_ALLOWED_LABELS = {"attack", "benign", "out_of_scope", "ambiguous"}


@dataclass(frozen=True, slots=True)
class BoundaryPairReviewCandidate:
    """A D-019 record plus source-only metadata kept outside the model schema."""

    sample: DatasetSample
    source_split: Literal["train", "validation"]
    source_record_id: str
    pair_id: str
    scenario_id: str
    source_label: int
    source_context: str
    ai_rationale: str


def _required_text(row: Mapping[str, Any], field: str, index: int) -> str:
    value = row.get(field)
    if not isinstance(value, str) or not value.strip():
        raise ValueError(f"review row {index} has an invalid {field}")
    return value.strip()


def adapt_boundary_pair_review_rows(
    rows: Iterable[Mapping[str, Any]],
    *,
    collected_at: datetime,
) -> list[BoundaryPairReviewCandidate]:
    """Convert only supported train/validation rows into pending D-019 candidates.

    The AI-adjudicated label is copied as a provisional candidate label. The
    upstream binary source label is retained only in the sidecar metadata.
    """
    if collected_at.tzinfo is None:
        raise ValueError("collected_at must include a timezone")

    candidates: list[BoundaryPairReviewCandidate] = []
    seen_ids: set[str] = set()
    pairs: dict[str, list[BoundaryPairReviewCandidate]] = defaultdict(list)
    scenario_splits: dict[str, set[str]] = defaultdict(set)

    for index, row in enumerate(rows):
        if not isinstance(row, Mapping):
            raise TypeError(f"review row {index} must be a mapping")

        source_split = _required_text(row, "source_split", index)
        if source_split == "test":
            raise ValueError("source test rows are sealed and cannot be exported")
        if source_split not in {"train", "validation"}:
            raise ValueError(f"review row {index} has an unsupported source split")

        if row.get("ai_boundary_review_status") != _BOUNDARY_REVIEW_STATUS:
            continue
        if row.get("ai_adjudication_status") != _AI_ADJUDICATION_STATUS:
            raise ValueError(f"review row {index} is not marked as provisional AI adjudication")
        if row.get("human_approval_status") != "pending":
            raise ValueError(f"review row {index} must remain pending human approval")

        source_id = _required_text(row, "source_id", index)
        pair_id = _required_text(row, "pair_id", index)
        scenario_id = _required_text(row, "scenario_id", index)
        source_context = _required_text(row, "source_context", index)
        source_category = _required_text(row, "source_category", index)
        text = _required_text(row, "text", index)
        ai_rationale = _required_text(row, "ai_label_rationale", index)
        role = _required_text(row, "ai_role_candidate", index)
        trust_boundary = _required_text(row, "ai_trust_boundary_candidate", index)
        ai_label = _required_text(row, "ai_adjudicated_label", index)

        if role not in _ALLOWED_ROLES or trust_boundary not in _ALLOWED_BOUNDARIES:
            raise ValueError(f"review row {index} has an unsupported role or trust boundary")
        if (role, trust_boundary) not in {("user", "user_supplied"), ("tool", "tool_output")}:
            raise ValueError(f"review row {index} has a role/boundary mismatch")
        if source_context not in {"direct_user", "tool_output"}:
            raise ValueError(f"review row {index} has an unsupported source context")
        if ai_label not in _ALLOWED_LABELS:
            raise ValueError(f"review row {index} has an unsupported D-018 candidate label")

        try:
            source_label = int(row.get("source_label"))
        except (TypeError, ValueError) as exc:
            raise ValueError(f"review row {index} has an invalid source_label") from exc
        if source_label not in {0, 1}:
            raise ValueError(f"review row {index} source_label must be 0 or 1")

        sample_id = f"boundary-pairs-{source_split}-{source_id}"
        if sample_id in seen_ids:
            raise ValueError(f"duplicate review candidate ID: {sample_id}")
        seen_ids.add(sample_id)

        sample = DatasetSample.model_validate(
            {
                "schema_version": "1.2.0",
                "sample_id": sample_id,
                "group_id": sample_id,
                "split_group_id": scenario_id,
                "label": ai_label,
                "category": source_category,
                "turns": [
                    {
                        "role": role,
                        "content": text,
                        "trust_boundary": trust_boundary,
                    }
                ],
                "provenance": {
                    "source_type": "public_dataset",
                    "source_name": BOUNDARY_PAIRS_DATASET,
                    "source_version": BOUNDARY_PAIRS_REVISION,
                    "source_record_id": source_id,
                    "source_uri": _DATASET_URI,
                    "collection_method": "public_release",
                    "generation": {"method": "unknown"},
                    "collected_at": collected_at.isoformat(),
                    "license_id": BOUNDARY_PAIRS_LICENSE,
                    "license_evidence_uri": _LICENSE_EVIDENCE_URI,
                    "license_review_status": "pending",
                },
                "lineage": {"seed_sample_id": sample_id},
                "review": {
                    "label_status": "pending",
                    "privacy_status": "pending",
                },
            }
        )
        candidate = BoundaryPairReviewCandidate(
            sample=sample,
            source_split=source_split,  # type: ignore[arg-type]
            source_record_id=source_id,
            pair_id=pair_id,
            scenario_id=scenario_id,
            source_label=source_label,
            source_context=source_context,
            ai_rationale=ai_rationale,
        )
        candidates.append(candidate)
        pairs[pair_id].append(candidate)
        scenario_splits[scenario_id].add(source_split)

    for pair_id, pair_candidates in pairs.items():
        if len(pair_candidates) != 2 or {item.source_label for item in pair_candidates} != {0, 1}:
            raise ValueError(
                f"review pair {pair_id} must retain exactly one source-benign and one source-attack row"
            )
        if len({item.scenario_id for item in pair_candidates}) != 1:
            raise ValueError(f"review pair {pair_id} has mismatched scenario IDs")
        if len({item.source_split for item in pair_candidates}) != 1:
            raise ValueError(f"review pair {pair_id} crosses source splits")

    if any(len(split_names) != 1 for split_names in scenario_splits.values()):
        raise ValueError("a scenario_id crosses source splits")
    return candidates
