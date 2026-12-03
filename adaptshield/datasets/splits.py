from __future__ import annotations

import hashlib
import json
import re
from datetime import datetime
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field, model_validator

from adaptshield.datasets.schema import DATASET_SCHEMA_VERSION, DatasetSample

DatasetSplit = Literal["train", "validation", "frozen_test", "cross_source"]
_GROUP_ID_PATTERN = re.compile(r"^[A-Za-z0-9][A-Za-z0-9._:-]{0,127}$")


class DatasetSplitManifest(BaseModel):
    """Group-level split assignment; individual sample IDs are never assigned directly."""

    model_config = ConfigDict(extra="forbid")

    manifest_version: Literal["1.0.0"] = "1.0.0"
    schema_version: Literal["1.0.0"] = DATASET_SCHEMA_VERSION
    dataset_id: str = Field(min_length=1, max_length=128)
    dataset_version: str = Field(min_length=1, max_length=128)
    created_at: datetime
    split_strategy: Literal["group_stratified", "manual", "cross_source_holdout"]
    seed: int | None = None
    group_assignments: dict[str, DatasetSplit] = Field(min_length=1)
    notes: str | None = Field(default=None, max_length=1_000)

    @model_validator(mode="after")
    def validate_manifest(self) -> DatasetSplitManifest:
        if self.created_at.tzinfo is None:
            raise ValueError("created_at must include a timezone")
        if self.split_strategy == "group_stratified" and self.seed is None:
            raise ValueError("group_stratified manifests require a seed")
        invalid_ids = [
            group_id
            for group_id in self.group_assignments
            if not _GROUP_ID_PATTERN.fullmatch(group_id)
        ]
        if invalid_ids:
            raise ValueError("group_assignments contains an invalid group ID")
        return self


def _canonical_json(value: dict) -> bytes:
    return json.dumps(
        value,
        sort_keys=True,
        separators=(",", ":"),
        ensure_ascii=False,
    ).encode("utf-8")


def dataset_sample_sha256(sample: DatasetSample) -> str:
    """Hash a canonical serialized record without exposing its content in a manifest."""
    record = sample.model_dump(mode="json", exclude_none=False)
    return hashlib.sha256(_canonical_json(record)).hexdigest()


def dataset_split_manifest_sha256(manifest: DatasetSplitManifest) -> str:
    """Return a deterministic hash of the complete group-level split manifest."""
    record = manifest.model_dump(mode="json", exclude_none=False)
    return hashlib.sha256(_canonical_json(record)).hexdigest()


def validate_dataset_split(
    samples: list[DatasetSample],
    manifest: DatasetSplitManifest,
) -> None:
    """Validate record identity, seed/parent lineage, and complete group assignment."""
    if not samples:
        raise ValueError("dataset must contain at least one sample")

    samples_by_id: dict[str, DatasetSample] = {}
    for sample in samples:
        if sample.sample_id in samples_by_id:
            raise ValueError(f"duplicate sample_id: {sample.sample_id}")
        samples_by_id[sample.sample_id] = sample

    dataset_groups = {sample.group_id for sample in samples}
    manifest_groups = set(manifest.group_assignments)
    missing_groups = dataset_groups - manifest_groups
    extra_groups = manifest_groups - dataset_groups
    if missing_groups:
        raise ValueError(f"missing group assignments: {sorted(missing_groups)}")
    if extra_groups:
        raise ValueError(f"manifest contains unknown groups: {sorted(extra_groups)}")

    for sample in samples:
        seed_id = sample.lineage.seed_sample_id
        seed_sample = samples_by_id.get(seed_id)
        if seed_sample is None:
            raise ValueError(f"missing seed sample {seed_id} for {sample.sample_id}")
        if seed_sample.lineage.parent_sample_id is not None:
            raise ValueError(f"seed sample {seed_id} is not a root sample")

        parent_id = sample.lineage.parent_sample_id
        if parent_id is None:
            continue
        parent = samples_by_id.get(parent_id)
        if parent is None:
            raise ValueError(f"missing parent sample {parent_id} for {sample.sample_id}")
        if parent.group_id != sample.group_id:
            raise ValueError(f"parent sample {parent_id} belongs to a different group")
        if parent.lineage.seed_sample_id != seed_id:
            raise ValueError(f"parent sample {parent_id} has a different seed lineage")

        visited: set[str] = set()
        current = sample
        while current.lineage.parent_sample_id is not None:
            if current.sample_id in visited:
                raise ValueError(f"mutation lineage cycle detected at {current.sample_id}")
            visited.add(current.sample_id)
            next_sample = samples_by_id.get(current.lineage.parent_sample_id)
            if next_sample is None:
                raise ValueError(
                    f"missing parent sample {current.lineage.parent_sample_id} "
                    f"for {current.sample_id}"
                )
            current = next_sample
        if current.sample_id != seed_id:
            raise ValueError(f"lineage for {sample.sample_id} does not terminate at seed {seed_id}")


def frozen_test_manifest_sha256(
    samples: list[DatasetSample],
    manifest: DatasetSplitManifest,
) -> str:
    """Hash frozen-test membership and canonical record hashes, not raw text."""
    validate_dataset_split(samples, manifest)
    frozen_groups = sorted(
        group_id
        for group_id, split in manifest.group_assignments.items()
        if split == "frozen_test"
    )
    if not frozen_groups:
        raise ValueError("manifest has no frozen_test groups")
    frozen_group_set = set(frozen_groups)
    frozen_samples = sorted(
        (
            {
                "sample_id": sample.sample_id,
                "record_sha256": dataset_sample_sha256(sample),
            }
            for sample in samples
            if sample.group_id in frozen_group_set
        ),
        key=lambda record: record["sample_id"],
    )
    payload = {
        "manifest_version": manifest.manifest_version,
        "schema_version": manifest.schema_version,
        "dataset_id": manifest.dataset_id,
        "dataset_version": manifest.dataset_version,
        "split_strategy": manifest.split_strategy,
        "seed": manifest.seed,
        "split": "frozen_test",
        "group_ids": frozen_groups,
        "samples": frozen_samples,
    }
    return hashlib.sha256(_canonical_json(payload)).hexdigest()
