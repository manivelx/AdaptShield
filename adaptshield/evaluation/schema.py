from __future__ import annotations

import re
from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field, model_validator

from adaptshield.datasets.schema import DatasetLabel, DatasetRole

_SHA256 = re.compile(r"^[a-f0-9]{64}$")
_ID = r"^[A-Za-z0-9][A-Za-z0-9._:-]{0,127}$"


class EvaluationTurn(BaseModel):
    """A turn for evaluation only; trust boundaries remain explicit."""

    model_config = ConfigDict(extra="forbid")

    role: DatasetRole
    content: str = Field(min_length=1, max_length=20_000)
    trust_boundary: str = Field(min_length=1, max_length=64)


class EvaluationReview(BaseModel):
    model_config = ConfigDict(extra="forbid")

    label_status: str = "pending"
    privacy_status: str = "pending"
    label_policy_version: str | None = None
    reviewed_by: str | None = None
    reviewed_at: datetime | None = None

    @model_validator(mode="after")
    def validate_review(self) -> EvaluationReview:
        if self.label_status not in {"pending", "approved", "rejected"}:
            raise ValueError("invalid label_status")
        if self.privacy_status not in {"pending", "approved", "rejected"}:
            raise ValueError("invalid privacy_status")
        if self.reviewed_at is not None and self.reviewed_at.tzinfo is None:
            raise ValueError("reviewed_at must include a timezone")
        if self.label_status == "approved":
            if not self.label_policy_version:
                raise ValueError("approved labels require label_policy_version")
            if not self.reviewed_by or self.reviewed_at is None:
                raise ValueError("approved labels require reviewer and timestamp")
        if self.privacy_status == "approved" and (
            not self.reviewed_by or self.reviewed_at is None
        ):
            raise ValueError("approved privacy review requires reviewer and timestamp")
        return self


class EvaluationCase(BaseModel):
    """Immutable-source evaluation record, independent of training DatasetSample."""

    model_config = ConfigDict(extra="forbid")

    case_id: str = Field(min_length=1, max_length=128, pattern=_ID)
    scenario_id: str = Field(min_length=1, max_length=128, pattern=_ID)
    variant_id: str = Field(min_length=1, max_length=128, pattern=_ID)
    track: str = Field(min_length=1, max_length=64)
    expected_label: DatasetLabel
    turns: list[EvaluationTurn] = Field(min_length=1, max_length=1_000)
    source_dataset: str = Field(min_length=1, max_length=128)
    source_revision: str = Field(min_length=1, max_length=128)
    source_record_id: str = Field(min_length=1, max_length=256)
    source_file_sha256: str = Field(pattern=_SHA256)
    license_id: str = Field(min_length=1, max_length=128)
    source_metadata: dict[str, str | int | float | bool | None] = Field(default_factory=dict)
    review: EvaluationReview = Field(default_factory=EvaluationReview)


class EvaluationManifest(BaseModel):
    """Evaluation-only membership manifest; it has no train/validation split fields."""

    model_config = ConfigDict(extra="forbid")

    manifest_version: str = "1.0.0"
    evaluation_id: str = Field(min_length=1, max_length=128)
    created_at: datetime
    source_dataset: str = Field(min_length=1, max_length=128)
    source_revision: str = Field(min_length=1, max_length=128)
    source_file_sha256: str = Field(pattern=_SHA256)
    license_id: str = Field(min_length=1, max_length=128)
    license_review_status: str = "pending"
    label_policy_version: str = Field(pattern=r"^\d+\.\d+\.\d+$")
    partition: str = "external_evaluation"
    case_scenarios: dict[str, str] = Field(min_length=1)

    @model_validator(mode="after")
    def validate_manifest(self) -> EvaluationManifest:
        if self.created_at.tzinfo is None:
            raise ValueError("created_at must include a timezone")
        if self.license_review_status not in {"pending", "approved", "rejected"}:
            raise ValueError("invalid license_review_status")
        if self.partition != "external_evaluation":
            raise ValueError("evaluation manifest partition must be external_evaluation")
        for case_id, scenario_id in self.case_scenarios.items():
            if not re.fullmatch(_ID, case_id) or not re.fullmatch(_ID, scenario_id):
                raise ValueError("case_scenarios contains an invalid ID")
        return self
