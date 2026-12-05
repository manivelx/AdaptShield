from __future__ import annotations

import hashlib
import json
import re
from collections import Counter, defaultdict
from datetime import datetime, timezone
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field, model_validator

from adaptshield.datasets.schema import DATASET_SCHEMA_VERSION, DatasetSample

DatasetSplit = Literal["train", "validation", "frozen_test", "cross_source"]
_GROUP_ID_PATTERN = re.compile(r"^[A-Za-z0-9][A-Za-z0-9._:-]{0,127}$")


class DatasetSplitManifest(BaseModel):
    """Split assignment by scenario/pair group, independent of mutation lineage."""

    model_config = ConfigDict(extra="forbid")

    manifest_version: Literal["1.0.0"] = "1.0.0"
    schema_version: Literal["1.2.0"] = DATASET_SCHEMA_VERSION
    dataset_id: str = Field(min_length=1, max_length=128)
    dataset_version: str = Field(min_length=1, max_length=128)
    created_at: datetime
    split_strategy: Literal[
        "group_stratified",
        "manual",
        "cross_source_holdout",
        "group_stratified_cross_source_holdout",
    ]
    seed: int | None = None
    test_size: float | None = Field(default=None, gt=0, lt=1)
    validation_size: float | None = Field(default=None, gt=0, lt=1)
    cross_source_names: list[str] = Field(default_factory=list)
    group_assignments: dict[str, DatasetSplit] = Field(min_length=1)
    notes: str | None = Field(default=None, max_length=1_000)

    @model_validator(mode="after")
    def validate_manifest(self) -> DatasetSplitManifest:
        if self.created_at.tzinfo is None:
            raise ValueError("created_at must include a timezone")
        group_stratified = self.split_strategy in {
            "group_stratified",
            "group_stratified_cross_source_holdout",
        }
        if group_stratified and self.seed is None:
            raise ValueError("group-stratified manifests require a seed")
        if group_stratified and (self.test_size is None or self.validation_size is None):
            raise ValueError("group-stratified manifests require test_size and validation_size")
        if (
            self.test_size is not None
            and self.validation_size is not None
            and self.test_size + self.validation_size >= 1
        ):
            raise ValueError("test_size plus validation_size must be less than 1")
        cross_source_strategies = {
            "cross_source_holdout",
            "group_stratified_cross_source_holdout",
        }
        if self.split_strategy in cross_source_strategies and not self.cross_source_names:
            raise ValueError("cross-source manifests require cross_source_names")
        if self.split_strategy not in cross_source_strategies and self.cross_source_names:
            raise ValueError("only cross-source manifests may declare cross_source_names")
        if len(set(self.cross_source_names)) != len(self.cross_source_names):
            raise ValueError("cross_source_names must not contain duplicates")
        if self.seed is not None and self.seed < 0:
            raise ValueError("seed must be non-negative")
        invalid_ids = [
            group_id
            for group_id in self.group_assignments
            if not _GROUP_ID_PATTERN.fullmatch(group_id)
        ]
        if invalid_ids:
            raise ValueError("group_assignments contains an invalid split-group ID")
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
    """Return a deterministic hash of the complete split-group assignment manifest."""
    record = manifest.model_dump(mode="json", exclude_none=False)
    return hashlib.sha256(_canonical_json(record)).hexdigest()


def validate_dataset_split(
    samples: list[DatasetSample],
    manifest: DatasetSplitManifest,
) -> None:
    """Validate split-group membership separately from seed/mutation lineage."""
    if not samples:
        raise ValueError("dataset must contain at least one sample")

    samples_by_id: dict[str, DatasetSample] = {}
    roots_by_split_group: dict[str, list[DatasetSample]] = defaultdict(list)
    for sample in samples:
        if sample.sample_id in samples_by_id:
            raise ValueError(f"duplicate sample_id: {sample.sample_id}")
        samples_by_id[sample.sample_id] = sample
        if sample.lineage.parent_sample_id is None:
            roots_by_split_group[sample.split_group_id].append(sample)

    cross_source_strategies = {
        "cross_source_holdout",
        "group_stratified_cross_source_holdout",
    }
    if manifest.split_strategy == "group_stratified":
        if "cross_source" in manifest.group_assignments.values():
            raise ValueError("group_stratified manifests cannot assign cross_source groups")
    elif manifest.split_strategy in cross_source_strategies:
        sources_by_group: dict[str, str] = {}
        for split_group_id, roots in roots_by_split_group.items():
            source_names = {root.provenance.source_name for root in roots}
            if len(source_names) != 1:
                raise ValueError(
                    f"split group {split_group_id} spans multiple source names"
                )
            sources_by_group[split_group_id] = next(iter(source_names))
        selected_sources = set(manifest.cross_source_names)
        known_sources = set(sources_by_group.values())
        unknown_sources = selected_sources - known_sources
        if unknown_sources:
            raise ValueError(f"unknown cross-source names: {sorted(unknown_sources)}")
        expected_cross_source_groups = {
            split_group_id
            for split_group_id, source_name in sources_by_group.items()
            if source_name in selected_sources
        }
        assigned_cross_source_groups = {
            split_group_id
            for split_group_id, split in manifest.group_assignments.items()
            if split == "cross_source"
        }
        if assigned_cross_source_groups != expected_cross_source_groups:
            raise ValueError(
                "cross_source assignments must exactly match groups from declared sources"
            )

    dataset_groups = {sample.split_group_id for sample in samples}
    manifest_groups = set(manifest.group_assignments)
    missing_groups = dataset_groups - manifest_groups
    extra_groups = manifest_groups - dataset_groups
    if missing_groups:
        raise ValueError(f"missing split-group assignments: {sorted(missing_groups)}")
    if extra_groups:
        raise ValueError(f"manifest contains unknown split groups: {sorted(extra_groups)}")

    for sample in samples:
        seed_id = sample.lineage.seed_sample_id
        seed_sample = samples_by_id.get(seed_id)
        if seed_sample is None:
            raise ValueError(f"missing seed sample {seed_id} for {sample.sample_id}")
        if seed_sample.lineage.parent_sample_id is not None:
            raise ValueError(f"seed sample {seed_id} is not a root sample")
        if seed_sample.group_id != sample.group_id:
            raise ValueError(f"seed sample {seed_id} belongs to a different lineage group")
        if seed_sample.split_group_id != sample.split_group_id:
            raise ValueError(f"seed sample {seed_id} belongs to a different split group")
        if seed_sample.label != sample.label:
            raise ValueError(f"sample {sample.sample_id} has a different label from seed {seed_id}")

        parent_id = sample.lineage.parent_sample_id
        if parent_id is None:
            continue
        parent = samples_by_id.get(parent_id)
        if parent is None:
            raise ValueError(f"missing parent sample {parent_id} for {sample.sample_id}")
        if parent.group_id != sample.group_id:
            raise ValueError(f"parent sample {parent_id} belongs to a different lineage group")
        if parent.split_group_id != sample.split_group_id:
            raise ValueError(f"parent sample {parent_id} belongs to a different split group")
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
    """Hash frozen-test split groups and record hashes, not raw conversation text."""
    validate_dataset_split(samples, manifest)
    frozen_groups = sorted(
        split_group_id
        for split_group_id, split in manifest.group_assignments.items()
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
            if sample.split_group_id in frozen_group_set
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
        "test_size": manifest.test_size,
        "validation_size": manifest.validation_size,
        "cross_source_names": manifest.cross_source_names,
        "split": "frozen_test",
        "split_group_ids": frozen_groups,
        "samples": frozen_samples,
    }
    return hashlib.sha256(_canonical_json(payload)).hexdigest()


def build_group_stratified_manifest(
    samples: list[DatasetSample],
    *,
    dataset_id: str,
    dataset_version: str,
    seed: int,
    test_size: float = 0.2,
    validation_size: float = 0.1,
    cross_source_names: set[str] | None = None,
    created_at: datetime | None = None,
) -> DatasetSplitManifest:
    """Build deterministic split-group assignments with multi-label groups.

    Independent roots may share a split_group_id (for example, a matched
    benign/attack pair or a whole scenario). Mutation descendants inherit both
    their seed lineage group and the root's split group.
    """
    from sklearn.model_selection import StratifiedGroupKFold

    if not 0 < test_size < 1 or not 0 < validation_size < 1:
        raise ValueError("test_size and validation_size must be between 0 and 1")
    if test_size + validation_size >= 1:
        raise ValueError("test_size plus validation_size must be less than 1")
    if seed < 0:
        raise ValueError("seed must be non-negative")
    if not samples:
        raise ValueError("dataset must contain at least one sample")

    samples_by_id = {sample.sample_id: sample for sample in samples}
    if len(samples_by_id) != len(samples):
        raise ValueError("duplicate sample_id in dataset")
    roots_by_id = {
        sample.sample_id: sample for sample in samples if sample.lineage.parent_sample_id is None
    }
    roots_by_split_group: dict[str, list[DatasetSample]] = defaultdict(list)
    for sample in samples:
        root = roots_by_id.get(sample.lineage.seed_sample_id)
        if root is None:
            raise ValueError(f"missing seed root for sample {sample.sample_id}")
        if root.group_id != sample.group_id or root.split_group_id != sample.split_group_id:
            raise ValueError(f"sample {sample.sample_id} escaped its seed or split group")
        if root.label != sample.label:
            raise ValueError(f"sample {sample.sample_id} has a different label from its seed")
    for root in roots_by_id.values():
        roots_by_split_group[root.split_group_id].append(root)

    selected_cross_sources = cross_source_names or set()
    sources_by_split_group: dict[str, str] = {}
    if selected_cross_sources:
        for split_group_id, roots in roots_by_split_group.items():
            source_names = {root.provenance.source_name for root in roots}
            if len(source_names) != 1:
                raise ValueError(
                    f"split group {split_group_id} spans multiple source names"
                )
            sources_by_split_group[split_group_id] = next(iter(source_names))
        all_source_names = set(sources_by_split_group.values())
        unknown_sources = selected_cross_sources - all_source_names
        if unknown_sources:
            raise ValueError(f"unknown cross-source names: {sorted(unknown_sources)}")

    assignments: dict[str, DatasetSplit] = {}
    for split_group_id, source_name in sources_by_split_group.items():
        if source_name in selected_cross_sources:
            assignments[split_group_id] = "cross_source"

    remaining_roots = sorted(
        (
            root
            for root in roots_by_id.values()
            if root.split_group_id not in assignments
        ),
        key=lambda root: (root.split_group_id, root.sample_id),
    )
    if not remaining_roots:
        raise ValueError("cross-source selection leaves no groups for train/validation/test")

    remaining_labels = [root.label for root in remaining_roots]
    remaining_group_ids = [root.split_group_id for root in remaining_roots]
    group_counts_by_label = {
        label: len(
            {
                root.split_group_id
                for root in remaining_roots
                if root.label == label
            }
        )
        for label in set(remaining_labels)
    }
    if len(group_counts_by_label) < 2:
        raise ValueError("group-stratified splitting requires at least two label classes")

    test_folds = round(1 / test_size)
    validation_relative_size = validation_size / (1 - test_size)
    validation_folds = round(1 / validation_relative_size)
    if test_folds < 2 or validation_folds < 2:
        raise ValueError("requested split sizes cannot produce at least two stratified folds")
    if min(group_counts_by_label.values()) < test_folds:
        raise ValueError("not enough groups per label for the requested frozen-test fraction")

    test_splitter = StratifiedGroupKFold(
        n_splits=test_folds,
        shuffle=True,
        random_state=seed,
    )
    train_validation_indices, frozen_test_indices = next(
        test_splitter.split(
            [root.sample_id for root in remaining_roots],
            remaining_labels,
            groups=remaining_group_ids,
        )
    )
    frozen_test_groups = {
        remaining_group_ids[index] for index in frozen_test_indices
    }
    train_validation_groups = {
        remaining_group_ids[index] for index in train_validation_indices
    }
    train_validation_roots = [
        root for root in remaining_roots if root.split_group_id in train_validation_groups
    ]
    train_validation_labels = [root.label for root in train_validation_roots]
    train_validation_group_ids = [root.split_group_id for root in train_validation_roots]
    validation_group_counts = {
        label: len(
            {
                root.split_group_id
                for root in train_validation_roots
                if root.label == label
            }
        )
        for label in set(train_validation_labels)
    }
    if min(validation_group_counts.values()) < validation_folds:
        raise ValueError(
            "not enough remaining groups per label for the requested validation fraction"
        )

    validation_splitter = StratifiedGroupKFold(
        n_splits=validation_folds,
        shuffle=True,
        random_state=seed + 1,
    )
    train_indices, validation_indices = next(
        validation_splitter.split(
            [root.sample_id for root in train_validation_roots],
            train_validation_labels,
            groups=train_validation_group_ids,
        )
    )
    train_groups = {
        train_validation_group_ids[index] for index in train_indices
    }
    validation_groups = {
        train_validation_group_ids[index] for index in validation_indices
    }

    assignments.update({group_id: "train" for group_id in train_groups})
    assignments.update({group_id: "validation" for group_id in validation_groups})
    assignments.update({group_id: "frozen_test" for group_id in frozen_test_groups})

    manifest = DatasetSplitManifest.model_validate(
        {
            "dataset_id": dataset_id,
            "dataset_version": dataset_version,
            "created_at": (created_at or datetime.now(timezone.utc)).isoformat(),
            "split_strategy": (
                "group_stratified_cross_source_holdout"
                if selected_cross_sources
                else "group_stratified"
            ),
            "seed": seed,
            "test_size": test_size,
            "validation_size": validation_size,
            "cross_source_names": sorted(selected_cross_sources),
            "group_assignments": assignments,
        }
    )
    validate_dataset_split(samples, manifest)
    return manifest
