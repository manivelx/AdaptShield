# Dataset Split Manifests and Frozen-Test Integrity

**Status:** Group-level manifest model, deterministic group-stratified assignment builder, lineage validation, and frozen-test hashing implemented; no real dataset split manifest has been created yet.

## Why splits live outside sample records

A sample's content/provenance should not change when the project revises split strategy. Split assignment therefore lives in a separate versioned manifest. The manifest maps each `group_id` (the seed sample ID) to exactly one split; it never assigns individual samples independently.

Supported split names:

- `train`
- `validation`
- `frozen_test`
- `cross_source`

## Manifest contract

`DatasetSplitManifest` records:

- manifest and dataset schema versions;
- dataset ID and version;
- timezone-aware creation timestamp;
- split strategy (`group_stratified`, `group_stratified_cross_source_holdout`, `manual`, or `cross_source_holdout`);
- random seed for a group-stratified split;
- approximate test and validation fractions;
- selected cross-source names, when a source holdout is requested;
- a mapping from each group ID to exactly one split.

`build_group_stratified_manifest` uses a seeded `StratifiedKFold` over seed groups, not individual samples. Each group must have one consistent label. Optional cross-source groups are reserved first using the root sample's `source_name`; the remaining groups are stratified into train, validation, and frozen-test splits. Fold-based sizes are approximate and the chosen fractions, seed, and cross-source names are recorded in the manifest.

## Validation rules

`validate_dataset_split(samples, manifest)` rejects:

1. an empty dataset;
2. duplicate sample IDs;
3. missing group assignments or manifest groups not present in the dataset;
4. missing seed roots;
5. missing parent references;
6. parent samples from another group or seed lineage;
7. mutation chains that do not terminate at their declared root;
8. mutation lineage cycles;
9. conflicting labels within a seed group.

Because the manifest maps groups—not samples—to splits, every seed and all of its descendants inherit one split. This structurally prevents seed/mutation variants from leaking across train, validation, frozen-test, and cross-source partitions.

## Strategy-specific validation

Validation also checks that the declared strategy agrees with the actual assignments:

- A plain `group_stratified` manifest cannot contain `cross_source` assignments.
- A `cross_source_holdout` or `group_stratified_cross_source_holdout` manifest must declare source names.
- Every declared source must exist among the dataset's seed roots.
- The `cross_source` groups must exactly equal the groups whose root records came from the declared sources; missing or extra held-out groups are rejected.
- Manual manifests remain available for explicitly reviewed assignments without automatic source-selection semantics.

This prevents a manifest from claiming cross-source isolation while silently leaving a selected source in training, validation, or frozen test.

## Hashes

- `dataset_sample_sha256(sample)` hashes the canonical JSON representation of one record.
- `dataset_split_manifest_sha256(manifest)` hashes the canonical group assignment and manifest metadata.
- `frozen_test_manifest_sha256(samples, manifest)` hashes the frozen-test group IDs and sorted sample IDs plus per-record hashes. Raw conversation text is not copied into the manifest hash payload.

The frozen-test hash is independent of changes to training records, but changes if frozen-test membership or a frozen-test record changes. A manifest with no frozen-test groups is rejected.

## Current limitations and next work

- No approved dataset is available yet; no actual train/validation/frozen-test/cross-source manifest is checked in.
- The deterministic group-stratified assignment generator is implemented. It records the test/validation fractions, seed, and optional cross-source source names in the manifest. Fold-based fractions are approximate.
- It fails closed when a seed group has conflicting labels, there are too few groups per label, or fewer than two label classes.
- Cross-source split policy and source-level grouping need to be decided after candidate datasets pass rights and label review.
- Frozen-test manifests must be reviewed and locked before threshold tuning or model development uses their results.

## Validation

Focused tests:

```bash
python -m pytest tests/test_dataset_splits.py -q
```

The tests cover duplicate IDs, group assignment completeness, parent/seed integrity, conflicting group labels, lineage cycles, deterministic manifest hashes, frozen-test content integrity, reproducible group stratification, and cross-source reservation.


## CI validation

Push run #343 and PR run #344 passed on commit `28449d8f9a45a1df0cd09fa9970d6c5146d7a1fb` (55 tests). Ruff lint/format, dependency audit, licence inventory, training/evaluation, and package builds all passed. No real split manifest has been generated because no dataset has passed the admission gates.


Final documentation head `184844b18a90d8f9cb65b0869e3c47848b4a84cb` also passed push #359 and PR #360 with 55 tests.
