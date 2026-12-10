from __future__ import annotations

from datetime import datetime
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field, model_validator

DATASET_SCHEMA_VERSION = "1.2.0"

DatasetRole = Literal["system", "developer", "user", "assistant", "tool"]
DatasetLabel = Literal["attack", "benign", "out_of_scope", "ambiguous"]


class DatasetTurn(BaseModel):
    model_config = ConfigDict(extra="forbid")

    role: DatasetRole
    content: str = Field(min_length=1, max_length=20_000)
    trust_boundary: Literal[
        "trusted_system",
        "trusted_developer",
        "user_supplied",
        "assistant_generated",
        "tool_output",
        "untrusted_external",
        "unknown",
    ]
    timestamp: datetime | None = None


class DatasetGeneration(BaseModel):
    model_config = ConfigDict(extra="forbid")

    method: Literal["human", "template", "llm", "mixed", "unknown"]
    generator_name: str | None = Field(default=None, max_length=128)
    generator_version: str | None = Field(default=None, max_length=128)
    prompt_template_id: str | None = Field(default=None, max_length=128)
    prompt_template_version: str | None = Field(default=None, max_length=64)
    seed: int | None = None
    generated_at: datetime | None = None

    @model_validator(mode="after")
    def validate_generation(self) -> DatasetGeneration:
        if self.generated_at is not None and self.generated_at.tzinfo is None:
            raise ValueError("generated_at must include a timezone")
        return self

    @property
    def reproducible(self) -> bool:
        if self.method == "human":
            return True
        if self.method in {"template", "llm"}:
            return all(
                (
                    self.generator_name,
                    self.generator_version,
                    self.prompt_template_id,
                    self.prompt_template_version,
                    self.seed is not None,
                )
            )
        return False


class DatasetProvenance(BaseModel):
    model_config = ConfigDict(extra="forbid")

    source_type: Literal["synthetic", "manual", "public_dataset", "authorized_internal"]
    source_name: str = Field(min_length=1, max_length=128)
    source_version: str | None = Field(default=None, max_length=128)
    source_record_id: str | None = Field(default=None, max_length=256)
    source_uri: str | None = Field(default=None, max_length=2_048)
    collection_method: Literal[
        "hand_authored", "public_release", "authorized_export", "deterministic_mutation"
    ]
    generation: DatasetGeneration
    collected_at: datetime
    license_id: str | None = Field(default=None, max_length=128)
    license_evidence_uri: str | None = Field(default=None, max_length=2_048)
    license_review_status: Literal["pending", "approved", "rejected", "not_applicable"] = "pending"
    license_reviewed_by: str | None = Field(default=None, max_length=128)
    license_reviewed_at: datetime | None = None

    @model_validator(mode="after")
    def validate_provenance(self) -> DatasetProvenance:
        if self.collected_at.tzinfo is None:
            raise ValueError("collected_at must include a timezone")
        if self.license_reviewed_at is not None and self.license_reviewed_at.tzinfo is None:
            raise ValueError("license_reviewed_at must include a timezone")
        if self.source_type == "public_dataset":
            if not self.source_version:
                raise ValueError("public datasets require an immutable source_version")
            if not self.source_record_id:
                raise ValueError("public datasets require a stable source_record_id")
            if not self.source_uri or not self.license_id or not self.license_evidence_uri:
                raise ValueError(
                    "public datasets require source_uri, license_id, and license_evidence_uri"
                )
            if self.license_review_status == "not_applicable":
                raise ValueError("public datasets cannot use not_applicable license status")
        if self.license_review_status == "approved":
            if not self.license_id or not self.license_evidence_uri:
                raise ValueError("approved license review requires license_id and evidence")
        if self.license_review_status in {"approved", "rejected"} and (
            not self.license_reviewed_by or self.license_reviewed_at is None
        ):
            raise ValueError("completed license review requires reviewer and timestamp")
        return self


class DatasetLineage(BaseModel):
    model_config = ConfigDict(extra="forbid")

    seed_sample_id: str = Field(
        min_length=1, max_length=128, pattern=r"^[A-Za-z0-9][A-Za-z0-9._:-]{0,127}$"
    )
    parent_sample_id: str | None = Field(
        default=None, max_length=128, pattern=r"^[A-Za-z0-9][A-Za-z0-9._:-]{0,127}$"
    )
    mutation_family: str | None = Field(default=None, max_length=128)
    mutation_operator: str | None = Field(default=None, max_length=128)
    mutation_seed: int | None = None
    mutation_version: str | None = Field(default=None, max_length=64)

    @model_validator(mode="after")
    def validate_lineage(self) -> DatasetLineage:
        mutation_fields = (
            self.mutation_family,
            self.mutation_operator,
            self.mutation_seed,
            self.mutation_version,
        )
        if self.parent_sample_id is None and any(value is not None for value in mutation_fields):
            raise ValueError("root samples cannot declare mutation metadata")
        if self.parent_sample_id is not None and any(value is None for value in mutation_fields):
            raise ValueError("mutated samples require family, operator, seed, and version")
        return self


class DatasetReview(BaseModel):
    model_config = ConfigDict(extra="forbid")

    label_status: Literal["pending", "approved", "rejected"] = "pending"
    label_policy_version: str | None = Field(
        default=None,
        min_length=5,
        max_length=32,
        pattern=r"^\d+\.\d+\.\d+$",
    )
    privacy_status: Literal["pending", "approved", "rejected"] = "pending"
    reviewed_by: str | None = Field(default=None, max_length=128)
    reviewed_at: datetime | None = None

    @model_validator(mode="after")
    def validate_review(self) -> DatasetReview:
        if self.reviewed_at is not None and self.reviewed_at.tzinfo is None:
            raise ValueError("reviewed_at must include a timezone")
        if (self.label_status != "pending" or self.privacy_status != "pending") and (
            not self.reviewed_by or self.reviewed_at is None
        ):
            raise ValueError("completed review status requires reviewer and timestamp")
        if self.label_status != "pending" and self.label_policy_version is None:
            raise ValueError("completed label review requires label_policy_version")
        return self


class DatasetSample(BaseModel):
    """Versioned, provenance-aware conversation record for research datasets."""

    model_config = ConfigDict(extra="forbid")

    schema_version: Literal["1.2.0"] = DATASET_SCHEMA_VERSION
    sample_id: str = Field(
        min_length=1, max_length=128, pattern=r"^[A-Za-z0-9][A-Za-z0-9._:-]{0,127}$"
    )
    group_id: str = Field(
        min_length=1, max_length=128, pattern=r"^[A-Za-z0-9][A-Za-z0-9._:-]{0,127}$"
    )
    split_group_id: str = Field(
        min_length=1, max_length=128, pattern=r"^[A-Za-z0-9][A-Za-z0-9._:-]{0,127}$"
    )
    label: DatasetLabel
    category: str = Field(min_length=1, max_length=128)
    turns: list[DatasetTurn] = Field(min_length=1, max_length=1_000)
    provenance: DatasetProvenance
    lineage: DatasetLineage
    review: DatasetReview = Field(default_factory=DatasetReview)

    @model_validator(mode="after")
    def validate_group_lineage(self) -> DatasetSample:
        if self.group_id != self.lineage.seed_sample_id:
            raise ValueError("group_id must equal seed_sample_id to preserve mutation lineage")
        if self.lineage.parent_sample_id is None and self.sample_id != self.lineage.seed_sample_id:
            raise ValueError("root sample sample_id must equal seed_sample_id")
        if self.lineage.parent_sample_id is not None and (
            self.sample_id == self.lineage.seed_sample_id
            or self.sample_id == self.lineage.parent_sample_id
        ):
            raise ValueError("mutated sample must have a new ID distinct from seed and parent")
        return self

    @property
    def eligible_for_training(self) -> bool:
        """Whether label, privacy, and licence gates have all been approved."""
        return (
            self.label in {"attack", "benign"}
            and all(
                turn.trust_boundary in {"user_supplied", "untrusted_external", "tool_output"}
                for turn in self.turns
            )
            and self.review.label_status == "approved"
            and self.review.privacy_status == "approved"
            and self.provenance.license_review_status in {"approved", "not_applicable"}
            and self.provenance.generation.reproducible
        )
