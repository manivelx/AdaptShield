# Evaluation-only Case and Manifest Model

**Implementation:** 2026-12-04  
**Status:** generic evaluation primitives implemented; Horizon adapter and dataset admission remain blocked  
**Label semantics:** D-018 / policy v1.0.0  
**Training schema:** D-019 / schema v1.1.0, unchanged

## Purpose

The training dataset model encodes training-oriented lineage and split assumptions. External evaluation sources may contain matched clean/injected variants that share a scenario identifier but legitimately have different expected labels. This module represents those records without relaxing training dataset validation.

## Public API

Import from `adaptshield.evaluation`:

- `EvaluationTurn`: role, content, and explicit trust boundary.
- `EvaluationCase`: stable case ID, scenario ID, variant ID, evaluation track, D-018 expected label, ordered turns, immutable source identity, file checksum, licence identifier, source metadata, and review state.
- `EvaluationReview`: label and privacy review state, policy version, reviewer, and timezone-aware review timestamp.
- `EvaluationManifest`: immutable source revision/URI, source file path and SHA-256, licence/evidence URI and approval state, policy version, and exact case-to-scenario membership.
- `validate_evaluation_manifest(cases, manifest)`: fail-closed validation before a frozen evaluation artifact is accepted.
- `evaluation_case_sha256(case)` and `evaluation_manifest_sha256(cases, manifest)`: canonical content and membership hashes.

## Invariants

1. Evaluation models are separate from `DatasetSample` and `DatasetSplitManifest`.
2. No train, validation, or training split assignment exists in the evaluation manifest. Its partition is fixed to `external_evaluation`.
3. Multiple cases may share one `scenario_id` and may have different D-018 labels.
4. Every case ID must occur exactly once and map to its actual scenario ID in the manifest.
5. Cases and manifest must agree on source dataset, immutable revision, source-file SHA-256, and licence identifier.
6. Freezing requires approved licence review, approved label review, approved privacy review, and matching label-policy version for every case.
7. Direct and benign-user tracks require user-supplied user turns. Indirect-pair tracks require an explicit external/tool trust boundary. Document-only tracks require untrusted external content.
8. Unknown D-018 labels are rejected by the shared four-way label type.
9. The training split validator's same-label-per-seed-group invariant is untouched.

## Deliberate limitations

- No Horizon-specific Parquet reader or filter is implemented.
- No source data has been downloaded, imported, or annotated.
- No detector scoring adapter exists yet. In particular, the current detector still consumes user-role text only; indirect/document tracks must not be passed to it by pretending tool content is user content.
- No training, fine-tuning, distillation, or augmentation path consumes these evaluation records.
- A passing model validation is not approval to retrieve or evaluate any third-party dataset. Project/source rights and privacy gates remain independent prerequisites.

## Verification

The evaluation unit tests cover paired cases with different labels, D-018 label validation, duplicate IDs, exact membership, scenario mapping, licence/review gates, source checksum binding, rejection of training partitions, deterministic hashing, timezone requirements, and trust-boundary constraints. The existing training dataset/split tests remain the authority for training invariants.


## Horizon source adapter

The candidate-only adapter is available from `adaptshield.evaluation`:

- `verify_horizon_public_file(path)` checks a local file against the pinned Horizon public-file SHA-256 without downloading it.
- `adapt_horizon_rows(rows, expected_count=1436)` applies the exact headline/judge/overlap predicate to parsed mappings and validates the required upstream columns.
- `HorizonCandidate` preserves the original source fields and scenario ID while exposing only a category-derived evaluation track.

The adapter is intentionally not a data-ingestion pipeline: it has no Parquet dependency, does not fetch data, does not create `EvaluationCase`, and does not assign `expected_label`. It rejects malformed flags, duplicate IDs, unsupported categories, missing pair task context, and selected-row count mismatches. Synthetic tests cover these conditions; no external dataset rows are included.
