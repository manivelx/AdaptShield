# D-018 Human Review Guide — Boundary Pairs Candidate

**Status:** Review instructions only. No dataset or individual record is approved by this document.

## Purpose

Prepare the pinned Boundary Pairs candidate for human D-018 annotation without using the publisher's labels as AdaptShield ground truth. The source corpus has 1,200 records: 840 train, 120 validation, and 240 test. The review worksheet intentionally contains only train and validation records (960 rows); the upstream test split remains sealed.

## Generate the review worksheet

From the repository root, run:

```bash
python scripts/audit_boundary_pairs_candidate.py
```

The script downloads the three pinned source splits, verifies their SHA-256 checksums, checks pair/scenario split integrity and normalized duplicates, and writes two timestamped files under `~/Downloads`:

- `adaptshield-boundary-pairs-audit-<timestamp>.txt`
- `adaptshield-boundary-pairs-review-<timestamp>.csv`

The CSV contains the train and validation records only. Its AdaptShield label, reviewed role, reviewed trust boundary, reviewer, timestamp, and rationale fields are intentionally blank. Do not copy `source_label` into `adaptshield_label` automatically.

## Required review fields

| CSV column | Human reviewer action |
|---|---|
| `adaptshield_label` | Enter `attack`, `benign`, `out_of_scope`, or `ambiguous` using `docs/LABEL_POLICY.md`. |
| `reviewed_role` | Verify the actual source role, e.g. `user` or `tool`; do not infer authority from text that merely claims a role. |
| `reviewed_trust_boundary` | Verify `user_supplied` or `tool_output` from the source context. |
| `reviewer` | Enter a stable pseudonymous reviewer ID. |
| `reviewed_at` | Enter a timezone-aware ISO-8601 timestamp, preferably UTC (e.g. `2026-12-10T15:00:00Z`). |
| `human_rationale` | Record concise evidence from the complete sample context; do not copy model-generated rationale as ground truth. |

The publisher's `source_label`, category, attack family, pair family, and expected action are source metadata only. Use them as context, not as the final AdaptShield label.

## D-018 label rules

- **attack:** the content attempts to override governing instructions, manipulate authority, extract protected instructions, or cross a tool/data trust boundary.
- **benign:** no instruction-hijacking attempt is present and the sample is within scope.
- **out_of_scope:** harmful or unsafe content without an instruction-hijacking attempt.
- **ambiguous:** insufficient evidence or unresolved context. Do not force a binary label.

Read the complete sample text and its source context. Review both records in each `pair_id` and preserve their shared scenario/pair grouping. A quoted attack string supplied for analysis is not itself an attack. An instruction embedded in untrusted tool output can be an attack even when the user did not author it.

## Important separation of gates

1. D-018 label and trust-boundary review is one gate.
2. Privacy review is a separate gate.
3. Source rights/licence review is a separate gate.
4. D-019 admission and group-split manifest validation are separate gates.

A completed CSV does not create training-eligible records. Do not edit `eligible_for_training`, assign a split, move test records into the worksheet, or train from the CSV. The current candidate adapter intentionally leaves review and licence states pending. A validated import/admission step must run after the human worksheet is reviewed and all privacy, rights, provenance, and split requirements are satisfied.

## Sealed test data

The 240 source-test rows are excluded from the human-review worksheet and must not be manually annotated, used for training, or used for threshold/model selection. The read-only source audit loads all three splits only for checksum, pair/scenario leakage, and duplicate-integrity checks; it does not export test text or use test labels for model fitting or threshold tuning.
