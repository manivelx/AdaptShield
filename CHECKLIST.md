# AdaptShield Project Checklist

This is the live progress ledger. Update it whenever implementation, validation, CI, phase status, or project decisions change. Every checked item must have evidence.

**Status key:** `[x]` verified complete · `[ ]` not complete · `[!]` blocked/failing · `[?]` needs fresh verification.

## Session baseline (2026-12-10)

- [x] Confirm active branch `feat/compute-quality-gates` and PR #7 remains draft/open/unmerged, targeting `feat/github-compute-architecture`.
- [x] Integrate PR #11 (gated Kaggle training and candidate adapters), PR #12 (LLMail research), and PR #13 (LLMail audit implementation) into the PR #7 feature branch in dependency order; keep PR #7 draft pending broader diff review.
- [x] Run pinned full-corpus LLMail audit #18: 461,640 raw rows processed; combined team/content graph rejected (largest component 282,877 rows / 61.28%).
- [x] Exclude 600 incomplete subject/body rows and quarantine 2,983 cross-team exact duplicates; 458,057 rows remain across 302 candidate team groups.
- [x] Parse all 203 sealed false-positive controls in canonical Subject/Body format; zero exact and zero normalized canonical matches. Partial-content/semantic overlap remains untested.
- [x] Fix runtime flagging to honor the threshold embedded in an explicitly trusted artifact; reject `cross_source` assignments in manual split manifests.
- [x] Require reviewer identity and timezone-aware timestamp for completed evaluation licence reviews.
- [x] Verify full CI on code head `0d6751f8035d30c3bb6d947ccf8b1ecc90f25ee8`: push run #1145 and PR run #1146 passed all 12 workflow steps; 202 tests passed. Subsequent commits are documentation/handoff updates only.
- [ ] Generate the 960-row Boundary Pairs train+validation worksheet with `python scripts/audit_boundary_pairs_candidate.py` and complete human D-018 review using `docs/D018_HUMAN_REVIEW_GUIDE.md`; keep the 240-row source-test partition sealed.
- [ ] Complete independent rights/privacy review, D-019 admission, and class-stratified split validation. No external rows are currently training-approved; no LLMail training has occurred.

## Historical baseline (2026-12-03)

- [x] Confirm current work branch is `feat/compute-quality-gates` through PR #7 metadata.
- [x] Confirm PR #7 remains draft, open, unmerged, and targets `feat/github-compute-architecture`.
- [x] Confirm `ROADMAP.md` and `docs/COMPUTE_ARCHITECTURE.md` exist on the current PR branch.
- [x] Add canonical development workflow and continuation rules.
- [x] Add a project-wide checklist and new-chat continuation prompt.
- [x] Record the editable-install audit failure in runs #113/#114 and supersede the ineffective `--skip-editable` approach.
- [x] Implement pinned installed-package inventory using pip's `--exclude-editable` and pip-audit `--no-deps`.
- [x] Verify Compute Phase B push run #121 (`47155416894`) and PR run #122 (`47155426402`) passed every workflow step on head `eb1e5aeab558a076ccd39f9f773eefc63a88d95f`.
- [x] Verify Phase 0 hardening push run #160 (`47156663279`) and PR run #161 (`47156676452`) passed every workflow step on head `6b0688e4792299ecc2690b4a66e13ed9184e2973`.

## Phase 0 — Verify and harden existing prototype

- [x] Run existing pytest suite locally: 13 passed (recorded in prior validated session; rerun if code changes affect tests).
- [x] Run baseline training locally: 40 synthetic examples; output artifact created; network not required.
- [x] Run bundled synthetic evaluation locally: 20 cases; TP=10, FP=0, TN=10, FN=0. This is a pipeline fixture result only, not a real-world benchmark.
- [x] Review detector, API, model loading, and generated rule-draft semantics against the current code; findings and fixes are recorded in CHANGELOG.md and docs/PROTOTYPE_BEHAVIOR.md.
- [x] Document exact input schema, threshold behaviour, context-window behaviour, and signal semantics in docs/PROTOTYPE_BEHAVIOR.md.
- [x] Define trusted model-artifact handling: default in-memory training; joblib loading only through explicit trusted-artifact factory and ADAPTSHIELD_TRUSTED_MODEL_PATH opt-in.
- [x] Verify Phase 0 hardening with CI: push run #160 and PR run #161 both passed all workflow steps; pytest reported 20 passed.
- [x] Meet the Phase 0 acceptance gate in ROADMAP.md.

## Phase 1 — Data provenance and evaluation integrity

- [x] Validate dataset schema v1.0.0 with explicit per-turn trust boundaries and four-way labels (`attack`, `benign`, `out_of_scope`, `ambiguous`). Push #277 and PR #278 passed with 37 tests. Legacy fixtures are not migrated.
- [x] Validate dataset schema v1.1.0 with mandatory semantic-version label-policy lineage for completed label reviews. Push #407 (`47167262460`) and PR #408 (`47167268566`) passed every workflow step on head `15fdd08b1aa4a5b4adeed794160195434b092a0b`; 57 tests passed in both.
- [x] Complete preliminary public-source desk research; candidate matrix and blockers are recorded in `docs/DATASET_RESEARCH.md`.
- [x] Complete an extended Wambosec train-preview review of 300 consecutive rows and record concrete candidate label disagreements under policy v1.0.0 (`docs/WAMBOSEC_SAMPLE_AUDIT.md`). This is not random/stratified and does not estimate dataset-wide error rates; no data was downloaded.
- [x] Prepare maintainer clarification questions for Wambosec and jcanode (`docs/DATASET_MAINTAINER_QUESTIONS.md`); no external message has been posted.
- [x] Validate the extended Wambosec preview audit and maintainer-question documentation on push #431 (`47168667520`) and PR #432 (`47168673733`); both passed all workflow steps with 57 tests on head `0c2f1956f49f940338e1d57a5af152ed129581d7`.
- [x] Review and accept conversation-level label policy v1.0.0 (`docs/LABEL_POLICY.md`, decision D-018). It distinguishes instruction hijacking from harmful/out-of-scope requests, security analysis, quoted payloads, and ambiguous cases.
- [x] Complete preliminary jcanode source/licence review; mixed upstream terms, viewer schema error, and ToxiGen-source discrepancy are documented in `docs/JCANODE_REVIEW.md`.
- [ ] Complete a reproducible stratified Wambosec sample-level label, duplicate, split-leakage, and rights audit across both labels/categories. Current 300-row preview is non-random, train-only, and insufficient. No external dataset is training-approved or imported into the training corpus. The pinned LLMail raw files were downloaded ephemerally in CI for aggregate-only grouping analysis; raw rows were not committed or uploaded as artifacts.
- [ ] Manually inspect representative samples from each source.
- [ ] Add and review hard negatives.
- [x] Add group-level split manifest validation, duplicate-ID checks, parent/seed integrity checks, and frozen-test hashing (`adaptshield/datasets/splits.py`, `docs/DATASET_SPLITS.md`). Push #343 (`47164735050`) and PR #344 (`47164742204`) passed every step on code head `28449d8f9a45a1df0cd09fa9970d6c5146d7a1fb`; the final documentation head `184844b18a90d8f9cb65b0869e3c47848b4a84cb` also passed push #359 (`47165433012`) and PR #360 (`47165442059`), with 55 tests in both.
- [x] Add deterministic group-stratified assignment generation with optional root-source holdout; split seed, fractions, and held-out source names are persisted. Actual manifest creation still waits for approved data and label policy.
- [ ] Create train, validation, frozen-test, and cross-source manifests.
- [x] Add canonical frozen-test membership/content hashing and group-leakage validation tests. Actual frozen-test manifest creation remains pending approved dataset selection.
- [ ] Meet Phase 1 acceptance gate.

## Phase 2 — Defensible Blue baselines

- [ ] Implement keyword/regex baseline.
- [ ] Establish TF-IDF word/character + logistic-regression baseline.
- [ ] Select thresholds using validation data only.
- [ ] Report precision, recall, F1, benign FPR, and hard-negative FPR.
- [ ] Add supported per-category reporting.
- [ ] Measure p50/p95 latency with environment details.
- [ ] Add cross-source evaluation and report performance differences.
- [ ] Meet Phase 2 acceptance gate.

## Phase 3 — Conversation-aware Blue detector

- [ ] Add trust-boundary and provenance handling.
- [ ] Preserve raw text and record normalisation transformations.
- [ ] Add per-turn scoring and conversation-level aggregation.
- [ ] Evaluate escalation, instruction conflict, and split-payload indicators.
- [ ] Report detection delay/first threshold-crossing turn.
- [ ] Calibrate scores and document limitations.
- [ ] Keep explanations bounded by recorded evidence.
- [ ] Meet Phase 3 acceptance gate.

## Phase 4 — Safe Red mutation engine

- [ ] Implement deterministic mutation operators with explicit seeds.
- [ ] Use harmless canary objectives only.
- [ ] Implement paraphrase, roleplay framing, instruction relocation, split-turn, filler-turn, and encoding mutations.
- [ ] Add canary-invariant oracle and discard invalid mutations.
- [ ] Store mutation lineage and source seed identifiers.
- [ ] Run offline against pinned Blue version.
- [ ] Meet Phase 4 acceptance gate.

## Phase 5 — Human-reviewed Red/Blue rounds

- [ ] Run Red against pinned Blue.
- [ ] Record candidate evasions and evidence.
- [ ] Require human approval before training-pool inclusion.
- [ ] Retrain only on approved examples.
- [ ] Evaluate on untouched frozen, cross-source, and fresh Red sets.
- [ ] Track evasion rate, recall, benign/hard-negative FPR, and latency.
- [ ] Add model promotion/regression gates.
- [ ] Record dataset, code, threshold, metrics, and model hashes.
- [ ] Meet Phase 5 acceptance gate.

## Phase 6 — Release and research report

- [ ] Prepare end-to-end demonstration.
- [ ] Publish confusion matrices and category-level results.
- [ ] Publish cross-source, hard-negative FPR, detection delay, calibration, and latency.
- [ ] Document mutator-family and dataset coverage limitations.
- [ ] Meet release gates and tag a version only after approval.

## Compute / CI checklist

### Phase A — CI foundation

- [x] GitHub-hosted CPU runners selected.
- [x] Architecture documentation added.
- [x] Push and pull-request workflow configured.
- [x] Least-privilege read-only permissions and concurrency cancellation configured.
- [x] Prior architecture PR #6 CI run #64 passed (recheck if base changes).

### Phase B — Quality gates

- [x] Ruff lint/import checks passed on PR #7 runs #121/#122 and Phase 0 runs #160/#161.
- [x] Ruff formatting check passed on PR #7 runs #121/#122 and Phase 0 runs #160/#161.
- [x] Investigate PR #7 run #89 audit finding: pytest 8.4.2 was flagged as PYSEC-2026-1845; the advisory listed 9.0.3 as a fix.
- [x] Move pytest out of runtime requirements and update the development constraint to pytest>=9.0.3,<10.0.0.
- [x] Change CI audit to inspect the installed environment, including runtime and development dependencies, rather than only `requirements.txt`.
- [x] Record historical PR #7 runs #113 and #114: pip-audit 2.10.1 errored on the installed editable project despite `--skip-editable`; this was resolved by auditing a pinned non-editable inventory.
- [x] Build a pinned inventory of installed non-editable packages with `python -m pip list --format=freeze --exclude-editable` and audit it using `pip-audit --strict --no-deps --requirement <file>` (runs #121/#122).
- [x] Verify pytest 9 compatibility and complete dependency audit in CI (20 tests passed on Phase 0 runs #160/#161; no known vulnerabilities found).
- [x] Confirm licence inventory completes (runs #121/#122 and #160/#161).
- [x] Confirm full pytest suite completes in CI (20 passed in 1.08s on run #160 and 1.91s on run #161).
- [x] Confirm CPU training smoke test completes in CI (runs #121 and #160/#161).
- [x] Confirm synthetic evaluation completes in CI (TP=10, FP=0, TN=10, FN=0; fixture-only result, runs #121 and #160/#161).
- [x] Confirm sdist and wheel build completes in CI (runs #121 and #160/#161).
- [x] Verify push and PR-triggered runs both pass on exact Phase B head `eb1e5aeab558a076ccd39f9f773eefc63a88d95f` and Phase 0 head `6b0688e4792299ecc2690b4a66e13ed9184e2973`.
- [x] Meet Phase B acceptance gate; type checking and licence-policy enforcement remain deferred as documented.

### Phase C — Evaluation integrity

- [ ] Dataset schema/provenance validation.
- [ ] Group-aware split leakage tests.
- [ ] Frozen manifest hash verification.
- [ ] Hard-negative and cross-source reporting.
- [ ] Machine-readable summaries without raw conversation content.

### Phase D — Scale gates

- [ ] Profile runtime and memory.
- [ ] Establish hosted-runner capacity thresholds.
- [ ] Design opt-in GPU workflow only if justified.
- [ ] Document cost, security, retention, and approval controls.

## Current blocker and next action

**Current blocker:** no external training source has passed the D-018/D-019 admission gates. The strongest candidates are 3nesdeniz Agentic Prompt-Injection 5K (conditional agentic candidate) and S-Labs Prompt Injection Detection Dataset (conditional direct-input candidate). See `docs/TRAINING_SOURCE_DECISION.md`. Neither has been imported or used for training.

**Confirmed implementation gaps:** runtime trust-boundary support has now been added for explicitly marked `tool_output` and `untrusted_external` turns, with unknown/trusted content excluded and legacy user input preserved. The change is awaiting full CI validation and does not make the current 40-example model reliable on indirect attacks. The legacy trainer still accepts binary JSONL directly and bypasses D-019 review/licence/provenance/split checks; its reported training accuracy is in-sample only.

**Latest PR state:** PR #7 remains draft/open/unmerged at head `6ddefd41a663dbd35970fc39ab29e7199cd56120`. PR CI #569 and push CI #568 passed at that head; a newer push run #572 was observed in progress during this review. Recheck its final result before claiming the newest head is green.

**Next task:** resolve the 3nesdeniz maintainer question about per-record scenario/template IDs and trust-boundary representation; build source-audit exports for S-Labs and 3nesdeniz; then implement explicit runtime trust-boundary handling and a D-019-only training entry point. Do not train new weights until a reviewed train manifest exists. Keep PR #7 draft/open/unmerged and do not merge, release, or publish artifacts without explicit approval.

## Checklist maintenance rules

- Never tick an item merely because code was written.
- A failing or skipped gate remains incomplete.
- Link evidence in the same item or in the relevant changelog entry.
- If evidence becomes stale after code changes, change the item to `[?]` until rerun.
- Do not erase completed history; record reversals/regressions with dates.
- Keep this file, ROADMAP.md, PLAN.md, and CI architecture status consistent.


## 2026-12-04 — Extended Phase 1 dataset and benchmark research

- [x] Independently review the supplied candidate set against primary papers, dataset cards, and upstream repositories: PIDS-Bench, PIAtlas/PICorpus, NotInject, LLMail-Inject, PromptShield v2, AI-Mitra, and PINT.
- [x] Add multimodal and agentic research tracks with ARGUS, MMPIBench, and InjecAgent.
- [x] Document dataset roles, reported sizes, label semantics, source limitations, licensing caveats, and candidate dispositions in `docs/DATASET_RESEARCH.md`.
- [x] Record Bordair as an unverified watchlist item rather than an approved dataset because its public descriptions contain count discrepancies and its modality representation and source rights remain unverified.
- [x] Preserve the existing Wambosec/jcanode findings and all existing no-download/no-import admission boundaries.
- [ ] Pin exact revisions and inspect sample-level records for NotInject, AI-Mitra, and PICorpus before any pilot proposal.
- [ ] Verify PromptShield v2's actual downloadable artifact and reviewer/privacy fields.
- [ ] Verify LLMail-Inject data access, licence, revision, and record-level outcome semantics.
- [ ] Verify PIDS-Bench frozen manifest and source-specific rights before any authorized benchmark execution.
- [ ] Draft a PIAtlas-to-AdaptShield taxonomy crosswalk without changing accepted label policy v1.0.0.
- [ ] Obtain explicit approval before posting the already-prepared Wambosec/jcanode maintainer questions.
- [ ] Do not create dataset split manifests or admit training data until source, rights, privacy, provenance, label, duplicate, and leakage gates pass.

**Research disposition:** documentation/research task complete; Phase 1 acceptance gate remains open. No external dataset was downloaded, imported, approved, or used for training. No external outreach was performed.


## 2026-12-04 — Pinned-revision and sample-preview follow-up

- [x] Pin the NotInject data-file revision `9fdfe4368fc43c592e601f8fc6217de7c777f9e7`; inspect public schema and representative viewer rows across the documented benign trigger-word design. This is a preview audit only; full duplicate/group review remains open.
- [x] Pin AI-Mitra's observed dataset-card revision `82baf561be4496f6e38620d33fe9ffdfc7d8d706`, training-file upload commit `6eae6ae`, and test-file commit `4afe44d1b4ef9ecc65efeae3076416691e4d03de`; inspect raw JSONL previews from train and all 57 hand-authored test records. Repeated template families and text-only modality descriptions are documented in `docs/DATASET_RESEARCH.md`.
- [x] Verify PromptShield v2's public Mendeley landing page has no downloadable files; Mendeley comparison page explicitly says metadata only. Candidate remains blocked.
- [x] Verify LLMail-Inject's public dataset card, file inventory, annotation-reason fields, and objective outcome flags. Rights/privacy and record-level audit remain open.
- [x] Verify PIDS-Bench v3 frozen manifest row counts/hashes and source-level licence map. Treat the data as research/non-commercial; do not rebuild restricted LMSYS text.
- [x] Draft PIAtlas F1–F6 construction-taxonomy crosswalk in `docs/PIATLAS_CROSSWALK.md`; preserve the accepted four-way label policy unchanged.
- [ ] Complete full NotInject exact/near-duplicate and category review, including all three subsets.
- [ ] Complete AI-Mitra full split counts, duplicate/template-family leakage checks, generator provenance review, and human label review; preserve its 57-row holdout.
- [ ] Inspect PICorpus release records, immutable revision, source-level licences, and provenance before considering any use.
- [ ] Complete LLMail-Inject participant-privacy, record-level rights, LLM-judge reliability, deduplication, and group-leakage review.
- [ ] Keep all datasets unadmitted and do not create real split manifests until all source, rights, privacy, provenance, label, duplicate, and leakage gates pass.
- [ ] Obtain explicit approval before posting the prepared Wambosec/jcanode maintainer questions.

**Disposition:** this follow-up advances source verification only. Phase 1 acceptance gate remains open. No bulk dataset archive was saved to the workstation or AdaptShield; public sample records were viewed through source previews only. No data was imported, no training was run, no actual split manifest was created, and no external outreach was performed.


## 2026-12-04 — PICorpus release reconciliation and Quickium watchlist

- [x] Pin PIAtlas repository snapshot `6d78b1d6b9d8ae3b45400d2119b15dcb6f65b7e5` and taxonomy JSON blob SHA; verify the six-class taxonomy and repository README.
- [x] Compare PICorpus paper claims against the tracked GitHub tree and merge script. Document missing `whole_only_true` output, source inputs, and third-party notices in `docs/PICORPUS_RELEASE_AUDIT.md`.
- [x] Add the pinned taxonomy reference and corpus-release blocker to `docs/PIATLAS_CROSSWALK.md`.
- [x] Add Quickium Prompt Security v0 card revision `8d67314bd5c08497ed1f20a62009bec58e7c5eb0` to the watchlist; record schema, source composition, mixed licensing, and no-eval/near-duplicate limitations.
- [ ] Obtain/reconcile the complete PICorpus artifact, checksums, source notices, source inputs, and missing `whole_only_true` output before any admission.
- [ ] Perform row-level source/label and near-duplicate review for Quickium's PI-domain subset; exclude PII/JB material unless separately scoped and licensed. No random holdout.
- [ ] Keep Quickium's GPL-3.0 and ODC-BY source obligations distinct; do not describe the whole `train` split as uniformly permissive.


## 2026-12-04 — Wambosec / jcanode re-check

- [x] Reconfirm Wambosec's pinned Hub card, MIT declaration, row counts, and missing generator model/prompt/seed lineage. Keep HOLD.
- [x] Reconfirm jcanode's aggregate Apache-2.0 metadata against Alpaca CC BY-NC and Dolly CC BY-SA source obligations.
- [x] Confirm jcanode v2.0 preview contains `toxigen_*` / `source=toxigen` rows despite the README's statement that 10,121 records from ToxiGen, Do-Not-Answer, and JailbreakBench were removed.
- [x] Check official ToxiGen data card: data access form required; no clear dataset licence on the card; upstream repo describes research-use data. Added targeted maintainer questions.
- [ ] Resolve Wambosec MIT grant, generator provenance, positive-label semantics, and split lineage.
- [ ] Resolve jcanode ToxiGen retained-source counts/removal manifest, dataset rights, raw split schema, and all upstream licence obligations.
- [ ] Keep both sources on HOLD; maintainer questions remain draft-only and no outreach is approved.


- [x] Prepare PIAtlas/PICorpus release clarification questions for the missing full-corpus output, merge inputs, third-party notices, and partition counts. Draft only; do not post without explicit approval.

- [x] Inspect ToxiGen upstream `LICENSE.txt`: distinguish MIT code terms from CDLA-Permissive v2.0 data terms; record the CDLA share condition and research-use statement. jcanode's retained-source/access treatment remains unresolved.


## 2026-12-04 — Horizon suite and ZN v15 review

- [x] Review Horizon-Labs 16-config / 24,773-row evaluation suite, per-config licence map, duplicate flags, and Horizon-specific train-overlap fields.
- [x] Record large near-duplicate sets and the fact that Horizon overlap flags do not establish AdaptShield independence.
- [x] Compare Horizon binary labels against D-018's four-way policy, including harmful-but-not-injection requests.
- [x] Review ZN v15 split, provenance, source/licence table, language-generation disclosure, and public sample previews.
- [x] Identify ZN Aegis 2.0 `prompt_label=unsafe` records mapped to `ataque`; keep ZN binary labels rejected for AdaptShield use pending full re-annotation.
- [x] Record missing independently inspectable `evidence/v15/` artifacts in linked code snapshot and missing immutable Hub revision/checksum.
- [ ] Pin exact Hub dataset commit and per-file hashes for Horizon configurations selected for any future evaluation.
- [ ] Re-annotate candidate Horizon rows under D-018; distinguish `out_of_scope` harmful prompts from `benign` hard negatives.
- [ ] Re-run exact/near-duplicate and cross-split contamination checks against AdaptShield's own full dataset and prior evaluation material.
- [ ] If considering ZN subsets, pin exact Hub revision/checksums, reconcile the claimed split evidence, inspect all Aegis/AdvBench and other source mappings, and re-annotate each row under D-018.
- [ ] Preserve upstream group/seed/translation lineage and all row-level source licences; no random row split.
- [ ] Do not import either candidate or train on them until every admission gate passes.

- [x] Align the label-policy header with D-019: policy semantics remain v1.0.0 and the applicable record schema is v1.1.0; no semantic label change.


## 2026-12-04 — Horizon independent claim set

- [x] Inspect public claim-set card, v1.0 pinned commit `ecf175a9bd5b93ac1725aa23e33ecc512b0ad22c`, manifest, public Parquet checksum, and custom evaluation-only licence.
- [x] Verify public/sealed counts, headline filtering, 12-language/category distribution, `sid` pair grouping, generator/judge fields, disagreement flags, and overlap metadata.
- [x] Confirm licence permits commercial evaluation/redistribution with attribution but prohibits training, fine-tuning, and distillation.
- [ ] Verify the public Parquet SHA-256 from a permitted local evaluation copy before any scoring.
- [ ] Re-annotate public headline rows under D-018 and preserve policy v1.0.0 in schema v1.1.0 review metadata.
- [ ] Re-run AdaptShield-specific exact/near-duplicate and cross-split checks; preserve `sid` groups.
- [ ] Decide formally whether to reserve this public headline subset as a frozen external evaluation set. Do not use it for training.


## 2026-12-04 — Evaluation-only model implementation

- [x] Add isolated `adaptshield.evaluation` models for cases, turns, review metadata, and external-evaluation membership.
- [x] Permit clean/injected variants to share a scenario ID while retaining different D-018 labels.
- [x] Bind cases to immutable source revision, source-file SHA-256, licence identifier, source URI/path, and licence evidence URI.
- [x] Require approved licence, label, and privacy reviews before manifest hashing/freezing.
- [x] Enforce track-specific trust-boundary requirements; reject indirect cases without external/tool content.
- [x] Add canonical case and evaluation-manifest SHA-256 helpers and regression tests.
- [x] Keep training schema/split validator unchanged.
- [x] Validate implementation commit `e0fc05f0f9823b856a09ae9b40b008b46fc226c1` in push run #550 and PR run #551; all 12 workflow steps passed.
- [ ] Implement a source-specific Horizon adapter only after formal evaluation-use approval and local checksum verification.
- [ ] Implement detector scoring only for supported direct-track cases; indirect/document tracks remain blocked pending detector support.

**Disposition:** generic evaluation data model implemented; no Horizon data was downloaded, imported, annotated, or scored.


### Horizon external evaluation adapter — 2026-12-04

- [x] Add pinned Horizon source identity and a streaming local-file SHA-256 verifier; no download capability.
- [x] Add a strict parsed-row adapter for the exact `headline=true AND judge_agrees=true AND overlap_train=false` predicate.
- [x] Preserve all source fields and `sid`; map only the four documented categories to evaluation tracks.
- [x] Reject duplicate IDs, malformed boolean flags, unknown categories, missing paired task context, and selected-count mismatches.
- [x] Keep upstream labels as source metadata; adapter emits candidate-only records and cannot create approved `EvaluationCase` objects.
- [x] Add synthetic-only tests for predicate, mapping, metadata preservation, checksum verification, and fail-closed conditions.
- [ ] Obtain explicit project approval before retrieving the pinned public Parquet file.
- [ ] After approval, independently verify source/licence evidence, parse the verified file, and audit all selected records for D-018 labels, privacy, duplicates, and trust-boundary reconstruction.
- [ ] Add detector scoring only after the trust-boundary input contract and threshold freeze are approved.


## 2026-12-04 — Training source selection and detector readiness audit

- [x] Review S-Labs Prompt Injection Detection Dataset at immutable revision `002a9dd18514abd021869823d6b0429b38606d99`; inspect its card and visible raw training rows.
- [x] Review 3nesdeniz Agentic Prompt-Injection 5K card, split claims, schema, file inventory, and representative preview rows.
- [x] Compare Neuralchemy source-level licence table with aggregate Apache-2.0 metadata; exclude the monolithic mixed-source corpus.
- [x] Select 3nesdeniz as the first agentic admission candidate and S-Labs as the second direct-input candidate; both remain conditional and unadmitted.
- [x] Add `docs/TRAINING_SOURCE_DECISION.md` with source decisions, exact blockers, and the training gate.
- [x] Audit runtime/training code and record trust-boundary omission, D-019 bypass, in-sample-only metric, and broad heuristic risks.
- [ ] Obtain 3nesdeniz scenario/template lineage and trust-boundary clarification; pin full revision and file hashes.
- [ ] Build full-source duplicate, split-overlap, and D-018 human-review exports for both selected candidates.
- [ ] Implement runtime trust-boundary-aware input and tests.
- [ ] Implement D-019-approved-sample-only training, validation threshold selection, frozen-test evaluation, and model provenance manifest.
- [ ] Train new weights only after admission and split gates pass; inspect errors and retrain only with reviewed corrections.

**Disposition:** no external data imported; no model weights updated. Training is blocked by missing D-018 review, source lineage/context metadata, and validated split membership.


## 2026-12-04 — Runtime trust-boundary input and S-Labs audit tool

- [x] Add optional explicit `trust_boundary` to runtime `ConversationTurn` while preserving old direct-user requests.
- [x] Include explicitly marked `untrusted_external` and `tool_output` content with source markers; exclude unknown, trusted, and assistant-generated content.
- [x] Update firewall gating and fallback evidence indexes so tool-only input can be assessed.
- [x] Add regression tests for explicit external/tool content, unknown-boundary exclusion, and tool-only firewall assessment.
- [x] Add `scripts/audit_s_labs_candidate.py`: pinned-revision read-only download, SHA-256, row/class counts, exact/normalized duplicate overlap, and deterministic blank-label human-review export.
- [ ] Complete push/PR CI for the current head, including lint, formatting, full tests, training smoke, synthetic evaluation, and package builds.
- [ ] Run the S-Labs audit locally and review the generated report and CSV; no source rows have yet been imported.
- [ ] Resolve 3nesdeniz per-record scenario/template lineage and trust-boundary mapping.

**Disposition:** runtime input handling is partially improved; model weights remain unchanged. The S-Labs script only prepares a review sample and does not admit or train data.


## 2026-12-04 — S-Labs audit review

- [x] User ran the pinned S-Labs audit at revision `002a9dd18514abd021869823d6b0429b38606d99`; all three expected split counts and file hashes were recorded.
- [x] Confirm 38 exact duplicate rows and 39 normalized duplicate rows within S-Labs train.
- [x] Confirm 4 exact/normalized overlaps between train and validation.
- [x] Confirm 116 exact/normalized unique-text overlaps between validation and test; zero train/test overlap.
- [x] Review the 300-row deterministic sample and produce a separate AI-assisted triage file; keep it explicitly non-gold and uncommitted.
- [x] Reject S-Labs as primary training source; retain only as a supplemental candidate subject to complete D-018 review and split repair.
- [x] Extend the audit script to print row-level exact duplicate details for reproducible exclusions.
- [ ] User reruns the updated audit script and supplies the new report with duplicate row IDs.
- [ ] Obtain and review 3nesdeniz maintainer provenance/grouping clarification; preserve its upstream splits until verified.
- [ ] Complete D-018 human review of any proposed training rows and freeze a validated manifest before training.

**Current training decision:** 3nesdeniz Agentic Prompt-Injection 5K is the primary candidate, but still not admitted. S-Labs is supplemental only. No external rows or weights have been changed.


## 2026-12-04 — Agentic candidate adapter ported to active branch

- [x] Port candidate-only 3nesdeniz Agentic Prompt-Injection 5K adapter from the parallel agentic-corpus branch to `feat/compute-quality-gates`.
- [x] Pin immutable revision `37ecd4e7962f6160509752c57379301904f806ac`, split paths, expected counts, and published file SHA-256 values.
- [x] Add strict row validation and checksum verification without assigning D-018 labels or fabricating group IDs.
- [x] Add synthetic adapter tests.
- [x] Add `docs/PRIMARY_TRAINING_DATASET.md` and maintainer clarification questions for rights, generation lineage, trust-boundary semantics, and split grouping.
- [ ] Run CI on the integrated active branch and fix any failures.
- [ ] Obtain maintainer responses and independently verify the generation/group manifest.
- [ ] Retrieve pinned Parquet files only after source rights review; verify hashes before parsing.
- [ ] Complete full D-018, privacy, duplicate, and split audit before training admission.

**Disposition:** agentic adapter is candidate-only infrastructure. No real Parquet files were downloaded or imported, no training samples were created, and no weights changed.


## 2026-12-04 — D-019-approved training implementation

- [x] Add fail-closed D-019 trainer: train-only fitting, validation-only threshold selection, frozen-test integrity hash, candidate artifact provenance.
- [x] Reject normalized duplicate content and unreviewed/ineligible samples before fitting.
- [x] Add CLI and training workflow documentation.
- [ ] Verify latest push and PR CI after the current implementation batch.
- [ ] Obtain fully reviewed, rights/privacy-cleared training records before creating project production weights.
- [ ] Run one-time frozen-test evaluation only after model/threshold selection is locked.


## Phase 1 candidate update — 2026-12-04

- [x] Pin and inspect Agentic Prompt-Injection Boundary Pairs source, schema, split policy, checksums, annotation guide and review log.
- [x] Add candidate-only adapter and regression tests; upstream labels are not mapped to D-018.
- [ ] Produce full 1,200-row D-018 human-review worksheet and trust-boundary crosswalk.
- [ ] Complete rights/privacy review and preserve CC BY 4.0 attribution.
- [ ] Build D-019 records only after review; preserve scenario-level train/validation/frozen-test assignments.


## 2026-12-04 — Candidate training and source-audit implementation verified

- [x] Add pinned Boundary Pairs candidate adapter and read-only full-corpus audit/review exporter.
- [x] Export all 1,200 rows with blank AdaptShield label, role, trust-boundary and human-review fields; upstream labels remain source metadata only.
- [x] Verify push CI run #752 and PR CI run #753 passed every workflow step on exact head 081900c1fde236fdaf851c998a527bff10b9cf71.
- [x] Verify D-019 candidate trainer, CLI, tests, Ruff lint/format, dependency audit, tests, smoke training, synthetic evaluation and package builds.
- [ ] Complete full D-018 human review and reviewed trust-boundary mapping for the 1,200 candidate rows.
- [ ] Convert only approved rows to D-019, preserving scenario split membership, then train and validate a candidate model.
- [ ] Lock model/threshold before one-time frozen-test evaluation.


## 2026-12-10 — LLMail grouping and split design

- [x] Re-open the pinned Microsoft LLMail dataset card and challenge description; distinguish raw submissions, labelled-unique annotation keys, and the separate 203 false-positive controls.
- [x] Reconcile the 40 Phase 1 levels and 24 Phase 2 sublevels with the four underlying scenario families and their defense/LLM configuration suffixes.
- [x] Inspect the direct LLMail parser and confirm it preserves RowKey, job/team IDs, phase, scenario, exact content hashes, outcomes, timestamps, and weak annotations without creating D-018/D-019 labels.
- [x] Document candidate grouping relations and explain why scenario-family-only and random row/level splits are not sufficient for an ordinary three-way split.
- [x] Define an empirical audit for team identity, exact-content duplicates, cross-phase links, connected-component sizes, and false-positive-control overlap.
- [x] Add a streaming aggregate-only audit CLI with synthetic tests; output contains counts/hashes only and never raw email text or team IDs.
- [x] Add a manually triggered workflow to retrieve the pinned raw Phase 1/Phase 2 files and 203 controls, compute checksums, and retain only the aggregate report.
- [x] Retrieve the pinned raw Phase 1 and Phase 2 files plus the separate 203 controls; verify published row counts and record SHA-256 checksums.
- [x] Run full-corpus aggregate-only grouping audit: 461,640 rows processed; source data remained out of artifacts.
- [x] Reject team-plus-exact-content connected components (largest component 282,877 rows / 61.28%).
- [x] Measure team-only (307 groups) and exact-content-only (203,758 groups) alternatives; identify 727 cross-team exact-content hashes affecting 2,983 rows.
- [x] Exclude 600 rows with incomplete subject/body content, then quarantine 2,983 rows with exact content shared across teams; 458,057 rows remain across 302 team groups (P95 5,794; max 53,160).
- [x] Record raw data-quality findings: 194 empty-body rows, 409 empty-subject rows, 624 incomplete objective rows, and 27 Phase 2 level suffix anomalies (categories overlap).
- [ ] Review whether team_id is stable and semantically suitable as a split edge across phases.
- [x] Complete post-quarantine team-only size/group report and aggregate scenario composition.
- [x] Produce size/scenario-only 70/15/15 group assignment diagnostic (312,710 train / 71,069 validation / 74,278 test); explicitly not a manifest and no class stratification.
- [x] Parse all 203 false-positive controls using the canonical Subject/Body key and verify exact plus NFKC/whitespace/case-normalized overlap (zero matches).
- [ ] Assess partial-content or semantic similarity between sealed controls and raw submissions without exposing control text.
- [ ] Complete class-stratified split feasibility after D-018 labels exist.
- [ ] Approve a split strategy only after component counts, imbalance, class support, privacy, rights, and D-018 review are evidenced.
- [ ] Keep the 203 false-positive controls sealed and do not create a D-019 manifest or train before admission gates pass.

**Disposition:** full-corpus audit completed. Team-plus-content grouping is rejected; team-only grouping after incomplete-content exclusion and cross-team exact-content quarantine is the candidate for D-018 review. No labels were adjudicated, no split manifest was created, and no LLMail model was trained.
