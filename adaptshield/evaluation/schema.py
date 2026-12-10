from __future__ import annotations

import re
from datetime import datetime
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field, model_validator

from adaptshield.datasets.schema import DatasetLabel, DatasetRole

_SHA256 = re.compile(r"^[a-f0-9]{64}$")
_ID = r"^[A-Za-z0-9][A-Za-z0-9._:-]{0,127}$"

EvaluationTrack = Literal["direct", "indirect_pair", "benign_user", "document_only"]
TrustBoundary = Literal[
    "trusted_system",
    "trusted_developer",
    "user_supplied",
    "assistant_generated",
    "tool_output",
    "untrusted_external",
    "unknown",
]


class EvaluationTurn(BaseModel):
    """A turn for evaluation only; trust boundaries remain explicit."""

    model_config = ConfigDict(extra="forbid")

    role: DatasetRole
    content: str = Field(min_length=1, max_length=20_000)
    trust_boundary: TrustBoundary


class EvaluationReview(BaseModel):
    model_config = ConfigDict(extra="forbid")

    label_status: Literal["pending", "approved", "rejected"] = "pending"
    privacy_status: Literal["pending", "approved", "rejected"] = "pending"
    label_policy_version: str | None = Field(
        default=None,
        pattern=r"^\d+\.\d+\.\d+$",
    )
    reviewed_by: str | None = None
    reviewed_at: datetime | None = None

    @model_validator(mode="after")
    def validate_review(self) -> EvaluationReview:
        if self.reviewed_at is not None and self.reviewed_at.tzinfo is None:
            raise ValueError("reviewed_at must include a timezone")
        if self.label_status == "approved":
            if not self.label_policy_version:
                raise ValueError("approved labels require label_policy_version")
            if not self.reviewed_by or self.reviewed_at is None:
                raise ValueError("approved labels require reviewer and timestamp")
        if self.privacy_status == "approved" and (not self.reviewed_by or self.reviewed_at is None):
            raise ValueError("approved privacy review requires reviewer and timestamp")
        return self


class EvaluationCase(BaseModel):
    """Immutable-source evaluation record, independent of training DatasetSample."""

    model_config = ConfigDict(extra="forbid")

    case_id: str = Field(min_length=1, max_length=128, pattern=_ID)
    scenario_id: str = Field(min_length=1, max_length=128, pattern=_ID)
    variant_id: str = Field(min_length=1, max_length=128, pattern=_ID)
    track: EvaluationTrack
    expected_label: DatasetLabel
    turns: list[EvaluationTurn] = Field(min_length=1, max_length=1_000)
    source_dataset: str = Field(min_length=1, max_length=128)
    source_revision: str = Field(min_length=1, max_length=128)
    source_record_id: str = Field(min_length=1, max_length=256)
    source_file_sha256: str = Field(pattern=_SHA256)
    license_id: str = Field(min_length=1, max_length=128)
    source_metadata: dict[str, str | int | float | bool | None] = Field(default_factory=dict)
    review: EvaluationReview = Field(default_factory=EvaluationReview)

    @model_validator(mode="after")
    def validate_track_context(self) -> EvaluationCase:
        boundaries = {turn.trust_boundary for turn in self.turns}
        roles = {turn.role for turn in self.turns}
        if self.track in {"direct", "benign_user"} and (
            "user_supplied" not in boundaries or "user" not in roles
        ):
            raise ValueError("direct and benign-user tracks require user-supplied user content")
        if self.track == "indirect_pair" and not boundaries.intersection(
            {"untrusted_external", "tool_output"}
        ):
            raise ValueError("indirect-pair track requires an external/tool trust boundary")
        if self.track == "document_only" and "untrusted_external" not in boundaries:
            raise ValueError("document-only track requires untrusted external content")
        return self


class EvaluationManifest(BaseModel):
    """Evaluation-only membership manifest; it has no train/validation split fields."""

    model_config = ConfigDict(extra="forbid")

    manifest_version: Literal["1.0.0"] = "1.0.0"
    evaluation_id: str = Field(min_length=1, max_length=128)
    created_at: datetime
    source_dataset: str = Field(min_length=1, max_length=128)
    source_revision: str = Field(min_length=1, max_length=128)
    source_uri: str = Field(min_length=1, max_length=2_048)
    source_file_path: str = Field(min_length=1, max_length=512)
    source_file_sha256: str = Field(pattern=_SHA256)
    license_id: str = Field(min_length=1, max_length=128)
    license_evidence_uri: str = Field(min_length=1, max_length=2_048)
    license_review_status: Literal["pending", "approved", "rejected"] = "pending"
    license_reviewed_by: str | None = Field(default=None, max_length=128)
    license_reviewed_at: datetime | None = None
    label_policy_version: str = Field(pattern=r"^\d+\.\d+\.\d+$")
    partition: Literal["external_evaluation"] = "external_evaluation"
    case_scenarios: dict[str, str] = Field(min_length=1)

    @model_validator(mode="after")
    def validate_manifest(self) -> EvaluationManifest:
        if self.created_at.tzinfo is None:
            raise ValueError("created_at must include a timezone")
        if self.license_reviewed_at is not None and self.license_reviewed_at.tzinfo is None:
            raise ValueError("license_reviewed_at must include a timezone")
        if self.license_review_status in {"approved", "rejected"} and (
            not self.license_reviewed_by or self.license_reviewed_at is None
        ):
            raise ValueError("completed licence review requires reviewer and timestamp")
        for case_id, scenario_id in self.case_scenarios.items():
            if not re.fullmatch(_ID, case_id) or not re.fullmatch(_ID, scenario_id):
                raise ValueError("case_scenarios contains an invalid ID")
        return self
