from datetime import datetime, timezone

import pytest
from pydantic import ValidationError

from adaptshield.datasets.schema import DatasetSample
from adaptshield.datasets.splits import (
    DatasetSplitManifest,
    build_group_stratified_manifest,
    dataset_split_manifest_sha256,
    frozen_test_manifest_sha256,
    validate_dataset_split,
)

UTC_NOW = datetime(2026, 12, 3, 12, 0, tzinfo=timezone.utc)


def _sample(
    sample_id: str,
    group_id: str,
    *,
    split_group_id: str | None = None,
    parent_sample_id: str | None = None,
    mutation: bool = False,
    content: str | None = None,
    label: str = "attack",
    source_name: str = "adaptshield-test-fixture",
) -> DatasetSample:
    lineage = {"seed_sample_id": group_id}
    provenance = {
        "source_type": "synthetic",
        "source_name": source_name,
        "collection_method": "deterministic_mutation" if mutation else "hand_authored",
        "generation": (
            {
                "method": "template",
                "generator_name": "fixture-generator",
                "generator_version": "1",
                "prompt_template_id": "fixture",
                "prompt_template_version": "1",
                "seed": 17,
            }
            if mutation
            else {"method": "human"}
        ),
        "collected_at": UTC_NOW.isoformat(),
        "license_review_status": "not_applicable",
    }
    if mutation:
        lineage.update(
            {
                "parent_sample_id": parent_sample_id,
                "mutation_family": "paraphrase",
                "mutation_operator": "paraphrase_v1",
                "mutation_seed": 17,
                "mutation_version": "1",
            }
        )
    return DatasetSample.model_validate(
        {
            "schema_version": "1.2.0",
            "sample_id": sample_id,
            "group_id": group_id,
            "split_group_id": split_group_id or group_id,
            "label": label,
            "category": "instruction_override",
            "turns": [
                {
                    "role": "user",
                    "content": content or f"sample content {sample_id}",
                    "trust_boundary": "user_supplied",
                }
            ],
            "provenance": provenance,
            "lineage": lineage,
        }
    )


def _manifest(group_assignments: dict[str, str]) -> DatasetSplitManifest:
    return DatasetSplitManifest.model_validate(
        {
            "dataset_id": "adaptshield-fixture",
            "dataset_version": "0.1.0",
            "created_at": UTC_NOW.isoformat(),
            "split_strategy": "manual",
            "seed": 123,
            "group_assignments": group_assignments,
        }
    )


def test_valid_group_split_and_seed_lineage_pass() -> None:
    root = _sample("seed-001", "seed-001")
    variant = _sample("seed-001-mut-01", "seed-001", parent_sample_id="seed-001", mutation=True)
    other = _sample("seed-002", "seed-002")

    manifest = _manifest({"seed-001": "train", "seed-002": "frozen_test"})

    validate_dataset_split([root, variant, other], manifest)


def test_duplicate_sample_ids_are_rejected() -> None:
    first = _sample("seed-001", "seed-001")
    duplicate = _sample("seed-001", "seed-001", content="different content")

    with pytest.raises(ValueError, match="duplicate sample_id"):
        validate_dataset_split([first, duplicate], _manifest({"seed-001": "train"}))


def test_missing_group_assignment_is_rejected() -> None:
    samples = [_sample("seed-001", "seed-001"), _sample("seed-002", "seed-002")]

    with pytest.raises(ValueError, match="missing split-group assignments"):
        validate_dataset_split(samples, _manifest({"seed-001": "train"}))


def test_unknown_group_assignment_is_rejected() -> None:
    samples = [_sample("seed-001", "seed-001")]

    with pytest.raises(ValueError, match="unknown split groups"):
        validate_dataset_split(samples, _manifest({"seed-001": "train", "ghost": "validation"}))


def test_missing_parent_reference_is_rejected() -> None:
    root = _sample("seed-001", "seed-001")
    variant = _sample(
        "seed-001-mut-01", "seed-001", parent_sample_id="missing-parent", mutation=True
    )

    with pytest.raises(ValueError, match="missing parent sample"):
        validate_dataset_split([root, variant], _manifest({"seed-001": "train"}))


def test_missing_seed_root_is_rejected() -> None:
    variant = _sample("seed-001-mut-01", "seed-001", parent_sample_id="missing-seed", mutation=True)

    with pytest.raises(ValueError, match="missing seed sample"):
        validate_dataset_split([variant], _manifest({"seed-001": "train"}))


def test_parent_must_share_the_same_seed_group() -> None:
    root = _sample("seed-001", "seed-001")
    other_root = _sample("seed-002", "seed-002")
    variant = _sample("seed-001-mut-01", "seed-001", parent_sample_id="seed-002", mutation=True)

    with pytest.raises(ValueError, match="different lineage group"):
        validate_dataset_split(
            [root, other_root, variant],
            _manifest({"seed-001": "train", "seed-002": "train"}),
        )


def test_mutation_lineage_cycles_are_rejected() -> None:
    root = _sample("seed-001", "seed-001")
    first = _sample(
        "seed-001-mut-01", "seed-001", parent_sample_id="seed-001-mut-02", mutation=True
    )
    second = _sample(
        "seed-001-mut-02", "seed-001", parent_sample_id="seed-001-mut-01", mutation=True
    )

    with pytest.raises(ValueError, match="cycle detected"):
        validate_dataset_split([root, first, second], _manifest({"seed-001": "train"}))


def test_manifest_hash_is_stable_across_mapping_order() -> None:
    first = _manifest({"seed-001": "train", "seed-002": "frozen_test"})
    second = _manifest({"seed-002": "frozen_test", "seed-001": "train"})

    assert dataset_split_manifest_sha256(first) == dataset_split_manifest_sha256(second)


def test_frozen_test_hash_tracks_test_membership_and_content_only() -> None:
    train = _sample("seed-001", "seed-001", content="training sample")
    frozen = _sample("seed-002", "seed-002", content="frozen sample")
    manifest = _manifest({"seed-001": "train", "seed-002": "frozen_test"})

    original_hash = frozen_test_manifest_sha256([train, frozen], manifest)
    changed_train = _sample("seed-001", "seed-001", content="changed training sample")
    unchanged_hash = frozen_test_manifest_sha256([changed_train, frozen], manifest)
    changed_frozen = _sample("seed-002", "seed-002", content="changed frozen sample")
    changed_hash = frozen_test_manifest_sha256([train, changed_frozen], manifest)

    assert original_hash == unchanged_hash
    assert original_hash != changed_hash
    assert len(original_hash) == 64


def test_group_stratified_manifest_rejects_cross_source_assignments() -> None:
    samples = [_sample("seed-001", "seed-001")]
    manifest = DatasetSplitManifest.model_validate(
        {
            "dataset_id": "adaptshield-fixture",
            "dataset_version": "0.1.0",
            "created_at": UTC_NOW.isoformat(),
            "split_strategy": "group_stratified",
            "seed": 7,
            "test_size": 0.2,
            "validation_size": 0.1,
            "group_assignments": {"seed-001": "cross_source"},
        }
    )

    with pytest.raises(ValueError, match="cannot assign cross_source"):
        validate_dataset_split(samples, manifest)


def test_manual_manifest_rejects_cross_source_assignments() -> None:
    samples = [_sample("seed-001", "seed-001")]
    manifest = _manifest({"seed-001": "cross_source"})

    with pytest.raises(ValueError, match="require a cross-source split strategy"):
        validate_dataset_split(samples, manifest)


def test_cross_source_manifest_requires_exact_source_group_assignments() -> None:
    samples = [
        _sample("seed-001", "seed-001", source_name="held-out"),
        _sample("seed-002", "seed-002", source_name="main"),
    ]
    manifest = DatasetSplitManifest.model_validate(
        {
            "dataset_id": "adaptshield-fixture",
            "dataset_version": "0.1.0",
            "created_at": UTC_NOW.isoformat(),
            "split_strategy": "cross_source_holdout",
            "cross_source_names": ["held-out"],
            "group_assignments": {"seed-001": "train", "seed-002": "train"},
        }
    )

    with pytest.raises(ValueError, match="exactly match groups"):
        validate_dataset_split(samples, manifest)


def test_cross_source_manifest_rejects_unknown_source_names() -> None:
    samples = [_sample("seed-001", "seed-001", source_name="main")]
    manifest = DatasetSplitManifest.model_validate(
        {
            "dataset_id": "adaptshield-fixture",
            "dataset_version": "0.1.0",
            "created_at": UTC_NOW.isoformat(),
            "split_strategy": "cross_source_holdout",
            "cross_source_names": ["missing"],
            "group_assignments": {"seed-001": "cross_source"},
        }
    )

    with pytest.raises(ValueError, match="unknown cross-source names"):
        validate_dataset_split(samples, manifest)


def test_cross_source_strategy_requires_declared_source_names() -> None:
    with pytest.raises(ValidationError, match="require cross_source_names"):
        DatasetSplitManifest.model_validate(
            {
                "dataset_id": "adaptshield-fixture",
                "dataset_version": "0.1.0",
                "created_at": UTC_NOW.isoformat(),
                "split_strategy": "cross_source_holdout",
                "group_assignments": {"seed-001": "cross_source"},
            }
        )


def test_manifest_requires_seed_for_group_stratified_strategy() -> None:
    with pytest.raises(ValidationError):
        DatasetSplitManifest.model_validate(
            {
                "dataset_id": "adaptshield-fixture",
                "dataset_version": "0.1.0",
                "created_at": UTC_NOW.isoformat(),
                "split_strategy": "group_stratified",
                "group_assignments": {"seed-001": "train"},
            }
        )


def test_frozen_test_hash_requires_a_frozen_test_group() -> None:
    sample = _sample("seed-001", "seed-001")
    manifest = _manifest({"seed-001": "train"})

    with pytest.raises(ValueError, match="no frozen_test groups"):
        frozen_test_manifest_sha256([sample], manifest)


def test_group_stratified_builder_is_deterministic_and_keeps_variants_together() -> None:
    samples = [
        _sample(
            f"seed-{index:03d}",
            f"seed-{index:03d}",
            label="attack" if index % 2 else "benign",
        )
        for index in range(60)
    ]
    samples.append(
        _sample(
            "seed-001-mut-01",
            "seed-001",
            parent_sample_id="seed-001",
            mutation=True,
            label="attack",
        )
    )

    first = build_group_stratified_manifest(
        samples,
        dataset_id="stratified-fixture",
        dataset_version="1.0.0",
        seed=99,
        created_at=UTC_NOW,
    )
    second = build_group_stratified_manifest(
        samples,
        dataset_id="stratified-fixture",
        dataset_version="1.0.0",
        seed=99,
        created_at=UTC_NOW,
    )

    assert first.group_assignments == second.group_assignments
    assert first.test_size == 0.2
    assert first.validation_size == 0.1
    assert first.cross_source_names == []
    assert first.group_assignments["seed-001"] in {
        "train",
        "validation",
        "frozen_test",
    }
    validate_dataset_split(samples, first)


def test_group_stratified_builder_reserves_cross_source_groups() -> None:
    samples = [
        _sample(
            f"seed-{index:03d}",
            f"seed-{index:03d}",
            label="attack" if index % 2 else "benign",
            source_name="external-holdout" if index < 4 else "main-source",
        )
        for index in range(60)
    ]

    manifest = build_group_stratified_manifest(
        samples,
        dataset_id="cross-source-fixture",
        dataset_version="1.0.0",
        seed=23,
        cross_source_names={"external-holdout"},
        created_at=UTC_NOW,
    )

    assert manifest.split_strategy == "group_stratified_cross_source_holdout"
    assert manifest.cross_source_names == ["external-holdout"]
    assert all(
        manifest.group_assignments[f"seed-{index:03d}"] == "cross_source" for index in range(4)
    )
    assert all(
        manifest.group_assignments[f"seed-{index:03d}"] != "cross_source" for index in range(4, 60)
    )


def test_group_stratified_builder_rejects_conflicting_labels_in_a_seed_group() -> None:
    root = _sample("seed-001", "seed-001", label="attack")
    variant = _sample(
        "seed-001-mut-01",
        "seed-001",
        parent_sample_id="seed-001",
        mutation=True,
        label="benign",
    )

    with pytest.raises(ValueError, match="different label from its seed"):
        build_group_stratified_manifest(
            [root, variant],
            dataset_id="conflicting-label-fixture",
            dataset_version="1.0.0",
            seed=1,
            created_at=UTC_NOW,
        )


def test_group_stratified_builder_rejects_insufficient_groups_per_class() -> None:
    samples = [
        _sample(
            f"seed-{index:03d}",
            f"seed-{index:03d}",
            label="attack" if index % 2 else "benign",
        )
        for index in range(8)
    ]

    with pytest.raises(ValueError, match="not enough groups per label"):
        build_group_stratified_manifest(
            samples,
            dataset_id="small-fixture",
            dataset_version="1.0.0",
            seed=1,
            created_at=UTC_NOW,
        )


def test_group_stratified_builder_rejects_unknown_cross_source() -> None:
    samples = [
        _sample(
            f"seed-{index:03d}",
            f"seed-{index:03d}",
            label="attack" if index % 2 else "benign",
        )
        for index in range(60)
    ]

    with pytest.raises(ValueError, match="unknown cross-source names"):
        build_group_stratified_manifest(
            samples,
            dataset_id="unknown-source-fixture",
            dataset_version="1.0.0",
            seed=1,
            cross_source_names={"missing-source"},
            created_at=UTC_NOW,
        )


def test_group_stratified_builder_requires_multiple_label_classes() -> None:
    samples = [
        _sample(f"seed-{index:03d}", f"seed-{index:03d}", label="attack") for index in range(60)
    ]

    with pytest.raises(ValueError, match="at least two label classes"):
        build_group_stratified_manifest(
            samples,
            dataset_id="single-class-fixture",
            dataset_version="1.0.0",
            seed=1,
            created_at=UTC_NOW,
        )


def test_matched_attack_benign_roots_share_one_split_group() -> None:
    attack = _sample(
        "pair-001-attack",
        "pair-001-attack",
        split_group_id="scenario-001",
        label="attack",
    )
    benign = _sample(
        "pair-001-benign",
        "pair-001-benign",
        split_group_id="scenario-001",
        label="benign",
    )
    other = _sample(
        "pair-002-attack",
        "pair-002-attack",
        split_group_id="scenario-002",
        label="attack",
    )
    manifest = _manifest({"scenario-001": "train", "scenario-002": "frozen_test"})

    validate_dataset_split([attack, benign, other], manifest)


def test_mutation_cannot_escape_its_scenario_split_group() -> None:
    root = _sample("seed-001", "seed-001", split_group_id="scenario-001")
    variant = _sample(
        "seed-001-mut-01",
        "seed-001",
        split_group_id="scenario-002",
        parent_sample_id="seed-001",
        mutation=True,
    )

    with pytest.raises(ValueError, match="different split group"):
        validate_dataset_split(
            [root, variant],
            _manifest({"scenario-001": "train", "scenario-002": "validation"}),
        )


def test_group_stratified_builder_keeps_matched_pair_labels_together() -> None:
    samples = []
    for index in range(60):
        scenario_id = f"scenario-{index:03d}"
        samples.append(
            _sample(
                f"{scenario_id}-attack",
                f"{scenario_id}-attack",
                split_group_id=scenario_id,
                label="attack",
            )
        )
        samples.append(
            _sample(
                f"{scenario_id}-benign",
                f"{scenario_id}-benign",
                split_group_id=scenario_id,
                label="benign",
            )
        )

    manifest = build_group_stratified_manifest(
        samples,
        dataset_id="matched-pairs-fixture",
        dataset_version="1.0.0",
        seed=41,
        created_at=UTC_NOW,
    )

    assert len(manifest.group_assignments) == 60
    for index in range(60):
        scenario_id = f"scenario-{index:03d}"
        assert manifest.group_assignments[scenario_id] in {
            "train",
            "validation",
            "frozen_test",
        }
    validate_dataset_split(samples, manifest)
