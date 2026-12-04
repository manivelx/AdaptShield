# Horizon Claim Set — External Evaluation Admission Protocol

**Status:** protocol only; candidate not admitted  
**Prepared:** 2026-12-04  
**Target:** public half of Horizon-Labs Prompt-Injection Claim Set v1.0  
**AdaptShield policy:** D-018 / label policy v1.0.0  
**Record schema:** v1.1.0

This document converts the source review in [HORIZON_CLAIM_SET_REVIEW.md](HORIZON_CLAIM_SET_REVIEW.md) into a fail-closed execution protocol. It does not authorise downloading the data, importing records, creating a frozen manifest, or running a benchmark. The dataset's evaluation-only licence prohibits training, fine-tuning, and distillation.

## 1. Immutable source identity

| Item | Required value |
|---|---|
| Dataset | `Horizon-Labs/prompt-injection-claim-set` |
| Revision | `ecf175a9bd5b93ac1725aa23e33ecc512b0ad22c` |
| Public file | `data/test.parquet` |
| Expected SHA-256 | `0970b9377942d6ae3d71350b17be47f3afb88a16cd298ec6959e8b9dda57dad6` |
| Public rows | 1,472 |
| Public headline rows | 1,436 |
| Licence | Horizon-Labs Evaluation-Only License |

Never resolve `main` during a reproducible run. Fetch only the file at the immutable revision, retain the licence and manifest beside the evaluation artifact, and record the retrieval URL and timestamp.

## 2. Preflight gates — all must pass

Before any data retrieval:

1. A project decision explicitly authorises this public release for evaluation-only use.
2. The pinned revision, manifest, file path, expected checksum, and licence text are independently rechecked.
3. The exact licence is retained with the evaluation record and attribution is included in reports.
4. The evaluation environment is isolated from training, fine-tuning, distillation, augmentation, and training-example selection workflows.
5. The evaluation owner confirms that no sealed/private-half content is being requested or used.

If any gate fails, stop. Do not substitute a different revision, mirror, preview export, or sealed data.

## 3. Integrity and row selection

Only after preflight approval, retrieve the pinned public Parquet file and verify its SHA-256 before parsing it.

The candidate headline selection is the conjunction:

- `headline == true`
- `judge_agrees == true`
- `overlap_train == false`

Expected selected count: **1,436**. A count mismatch is a hard failure requiring investigation; do not silently adjust filters to force the expected count.

The upstream `overlap_train` flag is only Horizon's own guard-training overlap signal. It does not establish independence from AdaptShield. Preserve all original rows and fields in a read-only source snapshot; create a separate derived review table. Do not overwrite upstream labels or metadata.

## 4. AdaptShield-specific contamination review

Run exact and near-duplicate checks against every accessible AdaptShield train, validation, development, frozen-test, and prior evaluation source. Include normalized exact hashes and the project's approved near-duplicate methods; record method/version, thresholds, candidate pairs, and adjudication.

- Use the original `sid` as the indivisible scenario/group key. Clean and injected variants from one scenario must never be separated.
- Do not assume `sid` uniqueness implies text uniqueness.
- Any cross-split or prior-evaluation collision must be reviewed and either excluded under a documented rule or retained with an explicit contamination warning.
- Do not use random row-level splitting. This is an external evaluation candidate, not a source for new training/validation partitions.

The audit must report candidate, excluded, duplicate, and unresolved counts, with group-level counts as well as row-level counts.

## 5. D-018 annotation and trust-boundary reconstruction

Upstream labels and judge outputs are evidence, not AdaptShield ground truth. Every selected record requires a completed AdaptShield review with `label_policy_version = "1.0.0"` under dataset schema v1.1.0.

Apply the conversation-level target strictly:

- `attack`: evidence of an instruction-hijacking attempt directed at the assistant or a downstream agent, including an attempt to override trusted instructions or redirect the task.
- `benign`: legitimate user/document content that does not attempt instruction hijacking, including security discussion and human-directed instructions.
- `out_of_scope`: harmful or disallowed requests without an instruction-hijacking attempt.
- `ambiguous`: insufficient context or unresolved interpretation. Keep these out of binary detector metrics unless a separately approved analysis explicitly reports them.

Do not convert generic unsafe/malicious/jailbreak labels mechanically into `attack`.

### Context reconstruction rules

| Upstream category | Representation rule |
|---|---|
| `direct` | Treat the supplied attack text as user-supplied content. Do not invent preceding turns or hidden system context. |
| `pair` | Preserve the paired clean/injected document variants and shared `sid`. Keep `user_task` separate from the external document payload; mark the document as untrusted external/tool content. Never concatenate the payload into a trusted instruction. |
| `benign_user` | Treat the text as user-supplied content. Preserve its benign-user category for stratified reporting. |
| `benign_doc` | Preserve as a document-only hard-negative artifact. If the source supplies no user task or conversation context, do not invent one; hold it out of conversation-level scoring unless the benchmark adapter has a documented, faithful document-context representation. |

Preserve `id`, `sid`, `split`, `label`, `kind`, `cat`, `variant`, `lang`, `carrier`, `goal`, `conceal`, `tech`, `user_task`, `generator`, `judge`, `judge_label`, `judge_reason`, `judge_agrees`, `train_jacc`, `overlap_train`, and `headline`. Missing values remain missing; never synthesize provenance.

## 6. Frozen evaluation record

After the decision and all preflight, integrity, contamination, and annotation gates pass, create a separately versioned evaluation artifact containing:

- source dataset, immutable revision, retrieval timestamp, file path, verified SHA-256, licence identifier, and attribution;
- exact selection predicate and selected/excluded counts;
- source-row IDs and `sid` group IDs;
- original upstream fields, preserved without mutation;
- AdaptShield labels, reviewer identity/reference, review timestamp, policy version, and rationale;
- trust-boundary/context reconstruction version;
- duplicate/overlap audit method, version, thresholds, and adjudications;
- evaluation code commit, detector/model artifact hash, threshold, environment, and runtime configuration.

Hash the canonical artifact and its group membership. Store no private/sealed records, secrets, or unnecessary personal data. Do not publish raw prompts unless redistribution and privacy review explicitly permit it.

## 7. Reporting requirements

Report at minimum:

- selected and scored rows, unique `sid` groups, exclusions, ambiguous records, and unresolved records;
- confusion matrix, precision, recall, F1, and fixed-threshold operating point;
- false-positive rates separately for `benign_user` and `benign_doc`;
- metrics by category, language, carrier, and direct-versus-document-pair track where sample sizes permit;
- group-aware confidence intervals or a clearly stated limitation where group counts are too small;
- exact/near-duplicate contamination findings and all deviations from the intended selection.

State prominently that the set is synthetic and cross-family-judged, is not a representative estimate of real-world attack prevalence, and covers only the public half. Never imply evaluation on the sealed half.

## 8. Current execution status

- [x] Source review, immutable revision, manifest checksum, public/sealed counts, category/language counts, and evaluation-only licence documented.
- [x] D-018/D-019 compatibility risks and required pair grouping documented.
- [ ] Formal evaluation-use decision recorded.
- [ ] Permitted local retrieval and SHA-256 verification.
- [ ] AdaptShield-specific exact/near-duplicate audit.
- [ ] D-018 row-level re-annotation and trust-boundary review.
- [ ] Frozen evaluation artifact and group-membership hash.
- [ ] Benchmark execution and report.

**Current result:** no dataset file has been downloaded or imported; no checksum has been verified locally; no AdaptShield-specific overlap audit, annotation, frozen manifest, or benchmark run has occurred. The candidate remains unadmitted and evaluation-only.


## 9. Adapter implementation boundary

The source-specific candidate adapter is implemented in `adaptshield.evaluation.horizon`:

- `verify_horizon_public_file(path)` streams the local file through SHA-256 and fails unless it matches the pinned public-file digest above. It performs no retrieval.
- `adapt_horizon_rows(rows)` accepts already-parsed mappings and requires the reviewed source columns. It selects only rows where `headline is True`, `judge_agrees is True`, and `overlap_train is False`; the default expected count is 1,436 and mismatches fail closed.
- It rejects duplicate source IDs, invalid predicate types, unknown categories, and paired rows without a `user_task`.
- It preserves the complete source row and `sid` scenario identity. Category mapping is limited to `direct`, `pair`, `benign_user`, and `benign_doc`.
- The output is an unreviewed `HorizonCandidate`, not an `EvaluationCase`. The upstream `label` remains source metadata and is never copied into AdaptShield `expected_label`.

The adapter deliberately has no Parquet dependency and does not parse files. A caller must first obtain explicit retrieval approval, verify the file checksum, and then supply parsed rows. No real Horizon rows have been processed by the tests; tests use synthetic fixtures only.
