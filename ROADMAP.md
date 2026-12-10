# AdaptShield Roadmap

This roadmap is based on the current repository implementation and the refined security-portfolio plan. It deliberately distinguishes existing code from future research.

## Status vocabulary

- **Present:** code or tests exist in the repository; execution is not independently confirmed by this document.
- **Planned:** not implemented yet.
- **Measured:** only after a reproducible evaluation has actually been run and its output reviewed.
- **Released:** only after the acceptance gate is met and a version is tagged.

## Current baseline

| Area | Repository state |
|---|---|
| Local word/character TF-IDF + logistic-regression classifier | Present |
| Local training from bundled JSONL | Present |
| Conversation input validation | Present |
| User-supplied plus explicitly marked untrusted-external/tool-output classifier input | Present (runtime support; model quality not yet validated) |
| Pattern-based evidence signals | Present |
| FastAPI /analyze and /health | Present |
| Text rule drafting | Present; not enforced |
| Small synthetic evaluation runner | Present |
| Pytest suite and GitHub Actions workflow | Present; latest integrated code head passed push run #1145 and PR run #1146 with 202 tests |
| Red Agent / Blue Agent adversarial loop | Planned |
| Frozen, group-aware, cross-source benchmark | Planned |
| Human-reviewed adversarial retraining | Planned |

Current fixtures contain 40 synthetic training examples and 20 synthetic evaluation cases. These are pipeline fixtures, not a representative benchmark. Runtime turns accept explicit trust boundaries and include marked external/tool content; trusted model artifacts carry a validation-selected threshold that runtime honors. No external model training has occurred. The LLMail full-corpus audit processed 461,640 rows; team-plus-content components were rejected, and 458,057 complete/non-duplicate rows remain in 302 candidate team groups after exclusion/quarantine. All 203 false-positive controls parsed canonically with zero exact or normalized canonical matches. This is dataset research, not an approved split or performance benchmark.

## Phase 0 — Verify and harden the existing prototype

**Goal:** make the current behaviour and its limitations precise before expanding the feature set.

- [x] Run the existing test suite and record the actual output: 202 tests passed in the latest integrated push/PR runs #1145/#1146 (Python 3.12).
- [x] Run the training command and synthetic evaluator: training smoke test passed; synthetic fixture produced TP=10, FP=0, TN=10, FN=0 on 20 cases. This is pipeline evidence only, not real-world performance. See CHECKLIST.md and CI runs #160/#161.
- [x] Review detector, API, model loading, and generated rule-draft semantics; identified stale-cache loading and misleading automatic block/log/retrain language.
- [x] Ensure rule drafts are explicitly non-executable and require human review; they do not claim to block, log, or retrain.
- [x] Document the exact input schema, threshold behaviour, context-window behaviour, and current signal semantics in `docs/PROTOTYPE_BEHAVIOR.md`.
- [x] Define trusted artifact handling: default in-memory training; serialized joblib loading only through an explicit trusted-artifact factory and opt-in environment path.
- [x] Verify these changes and regression tests on a fresh CI run: push #160 and PR #161 both passed all workflow steps.

**Acceptance gate:** met on 2026-12-03. Existing commands and tests have verified output; documented behaviour matches the code; regression tests pass on push and PR CI; no unverified performance claims.

## Phase 1 — Data provenance and evaluation integrity

- [x] Validate dataset schema v1.1.0 with roles, source/licence/generation provenance, per-turn trust boundaries, four-way labels, review status, seed/group/mutation lineage, and mandatory label-policy-version lineage (`docs/DATASET_SCHEMA.md`). Push #407 and PR #408 passed all steps with 57 tests on head `15fdd08b1aa4a5b4adeed794160195434b092a0b`.
- [x] Perform preliminary public-source desk research and record candidate/blocker matrix in `docs/DATASET_RESEARCH.md`.
- [x] Record preview-level Wambosec label/provenance observations and hold decision in `docs/WAMBOSEC_SAMPLE_AUDIT.md`.
- [x] Define and accept conversation-level label policy v1.0.0 separating attacks, benign, out-of-scope, and ambiguous records (`docs/LABEL_POLICY.md`, D-018).
- [x] Review and accept conversation-level label policy v1.0.0 (`docs/LABEL_POLICY.md`, D-018).
- [x] Persist the exact label-policy version in completed review metadata; schema v1.1.0 passed push #407/PR #408 (57 tests).
- [ ] Complete stratified sample-level label, provenance, duplicate, split-leakage, and source-level licence review before use. Wambosec preview-only audit is next; raw LLMail files were downloaded ephemerally in CI for aggregate-only audit; no raw rows were committed or uploaded as artifacts, and no dataset has been admitted to training.
- [ ] Manually inspect a sample from each source and record label problems.
- [ ] Add hard negatives: benign security discussions, quoted attack strings, and harmless roleplay.
- [x] Implement group-level split manifest, seed/parent lineage checks, deterministic group stratification, optional cross-source source holdout, and frozen-test hashing (`docs/DATASET_SPLITS.md`; push #343/PR #344 and final doc push #359/PR #360 passed with 55 tests).
- [ ] Create actual train, validation, frozen-test, and cross-source evaluation manifests after dataset admission.
- [ ] Add reviewed hard negatives and verify frozen-test isolation on an approved dataset.
- [ ] Never tune thresholds or train on the frozen test set.

**Acceptance gate:** admitted dataset with policy-versioned human-reviewed labels, documented source/licence/privacy/generation provenance, actual group-aware split manifests, hard-negative set, and frozen-set integrity check. Current code validates manifest structure; no real dataset manifest exists yet.

## Phase 2 — Defensible Blue baselines

- [ ] Implement a keyword/regex baseline.
- [x] Implement TF-IDF word + character n-grams with logistic regression as a reproducible baseline (synthetic fixture only; no external performance claim).
- [x] Implement threshold selection using validation data only in the fail-closed D-019 trainer; the selected threshold is embedded in the candidate artifact and honored by trusted runtime loading.
- [ ] Report precision, recall, F1, benign false-positive rate, and hard-negative false-positive rate.
- [ ] Add per-category reporting when labels support it.
- [ ] Add p50/p95 latency measurement with a documented machine and software environment.
- [ ] Add cross-source evaluation and report the performance drop from in-source evaluation.

**Acceptance gate:** baseline comparison is reproducible and reports methodology, dataset provenance, split method, tool versions, and hardware. No numbers are added to the README until measured.

## Phase 3 — Conversation-aware Blue detector

- [x] Add explicit trust-boundary and provenance handling for user, tool, and retrieved content in the schema/runtime path; external dataset admission and quality validation remain incomplete.
- [ ] Preserve raw input and record every normalisation transformation.
- [ ] Add per-turn scores and conversation-level aggregation.
- [ ] Evaluate escalation, instruction conflict, and split-payload indicators.
- [ ] Report the first turn at which the detector crosses its threshold.
- [ ] Calibrate probabilities and document limitations.
- [ ] Keep explanation text evidence-bounded; do not infer attacker intent.

**Acceptance gate:** multi-turn tests cover direct, indirect, split-turn, and benign quoted-content cases; evaluation includes detection delay and hard-negative false positives.

## Phase 4 — Safe Red mutation engine

- [ ] Create deterministic mutation operators with an explicit random seed.
- [ ] Use harmless canary objectives only; do not generate real harmful objectives.
- [ ] Include paraphrase, roleplay framing, instruction relocation, split-turn, filler-turn, and encoding mutations.
- [ ] Add an oracle that confirms the canary objective survives each mutation.
- [ ] Discard mutations that break the invariant.
- [ ] Store mutation lineage and source seed IDs.
- [ ] Run Red offline against a pinned Blue version.

**Acceptance gate:** deterministic replay, canary-invariant tests, lineage tracking, and no external target or victim-model dependency.

## Phase 5 — Human-reviewed Red/Blue rounds

- [ ] Run Red against the current Blue version.
- [ ] Record candidate evasions and evidence.
- [ ] Require human review before adding examples to the training pool.
- [ ] Retrain Blue using approved examples only.
- [ ] Re-evaluate on the untouched frozen set, cross-source set, and a fresh Red run.
- [ ] Track evasion rate, recall, benign FPR, hard-negative FPR, and latency per round.
- [ ] Add promotion gates so a new model cannot silently regress.
- [ ] Store dataset hashes, code commit, threshold, metrics, and model artifact hash in a model manifest.

**Acceptance gate:** a reproducible round-by-round chart and full evaluation record. Claim robustness improvement only if the evidence supports it without frozen-set leakage or unacceptable false-positive regression.

## Phase 6 — Release and research report

- [ ] Publish a short demo showing a conversation, Red mutation, Blue assessment, review, and re-evaluation.
- [ ] Publish confusion matrices and category-level results.
- [ ] Publish cross-source results, hard-negative FPR, detection delay, calibration, and p50/p95 latency.
- [ ] Document the limits of the Red mutator families and dataset coverage.
- [ ] Tag a release only after tests and acceptance gates are met.

## Non-negotiable evaluation rules

1. Never train or tune on the frozen test set.
2. Keep variants of a seed attack in one split.
3. Never train on unreviewed Red output.
4. Report hard-negative false positives.
5. Include cross-source evaluation.
6. Do not invent dataset sizes, metrics, or test results.
7. Do not describe detection as prevention.
