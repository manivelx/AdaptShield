# AdaptShield Project Checklist

This is the live progress ledger. Update it whenever implementation, validation, CI, phase status, or project decisions change. Every checked item must have evidence.

**Status key:** `[x]` verified complete · `[ ]` not complete · `[!]` blocked/failing · `[?]` needs fresh verification.

## Session baseline (2026-12-03)

- [x] Confirm current work branch is `feat/compute-quality-gates` through PR #7 metadata.
- [x] Confirm PR #7 remains draft, open, unmerged, and targets `feat/github-compute-architecture`.
- [x] Confirm `ROADMAP.md` and `docs/COMPUTE_ARCHITECTURE.md` exist on the current PR branch.
- [x] Add canonical development workflow and continuation rules.
- [x] Add a project-wide checklist and new-chat continuation prompt.
- [x] Record the editable-install audit failure in runs #113/#114 and supersede the ineffective `--skip-editable` approach.
- [x] Implement pinned installed-package inventory using pip's `--exclude-editable` and pip-audit `--no-deps`.
- [x] Verify both push run #121 (`47155416894`) and PR run #122 (`47155426402`) passed every workflow step on head `eb1e5aeab558a076ccd39f9f773eefc63a88d95f`.

## Phase 0 — Verify and harden existing prototype

- [x] Run existing pytest suite locally: 13 passed (recorded in prior validated session; rerun if code changes affect tests).
- [x] Run baseline training locally: 40 synthetic examples; output artifact created; network not required.
- [x] Run bundled synthetic evaluation locally: 20 cases; TP=10, FP=0, TN=10, FN=0. This is a pipeline fixture result only, not a real-world benchmark.
- [x] Review detector, API, model loading, and generated rule-draft semantics against the current code; findings and fixes are recorded in CHANGELOG.md and docs/PROTOTYPE_BEHAVIOR.md.
- [x] Document exact input schema, threshold behaviour, context-window behaviour, and signal semantics in docs/PROTOTYPE_BEHAVIOR.md.
- [x] Define trusted model-artifact handling: default in-memory training; joblib loading only through explicit trusted-artifact factory and ADAPTSHIELD_TRUSTED_MODEL_PATH opt-in.
- [ ] Verify Phase 0 hardening with CI on the new head, then meet the Phase 0 acceptance gate in ROADMAP.md.

## Phase 1 — Data provenance and evaluation integrity

- [ ] Define versioned dataset schema and required provenance fields.
- [ ] Inspect candidate dataset availability, licence, provenance, and label quality.
- [ ] Manually inspect representative samples from each source.
- [ ] Add and review hard negatives.
- [ ] Implement group-aware splits and seed/mutation lineage.
- [ ] Create train, validation, frozen-test, and cross-source manifests.
- [ ] Hash frozen test manifest and enforce group-leakage checks.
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

- [x] Ruff lint/import checks passed on PR #7 runs #121 and #122.
- [x] Ruff formatting check passed on PR #7 runs #121 and #122.
- [x] Investigate PR #7 run #89 audit finding: pytest 8.4.2 was flagged as PYSEC-2026-1845; the advisory listed 9.0.3 as a fix.
- [x] Move pytest out of runtime requirements and update the development constraint to pytest>=9.0.3,<10.0.0.
- [x] Change CI audit to inspect the installed environment, including runtime and development dependencies, rather than only `requirements.txt`.
- [!] PR #7 runs #113 and #114 confirmed that pip-audit 2.10.1 still errors on the installed editable project despite `--skip-editable`; this is an editable-distribution handling error, not a vulnerability report.
- [x] Build a pinned inventory of installed non-editable packages with `python -m pip list --format=freeze --exclude-editable` and audit it using `pip-audit --strict --no-deps --requirement <file>` (runs #121/#122).
- [x] Verify pytest 9 compatibility and complete dependency audit in CI (14 tests passed; no known vulnerabilities found).
- [x] Confirm licence inventory completes (runs #121/#122).
- [x] Confirm full pytest suite completes in CI (14 passed in 1.24s on run #121).
- [x] Confirm CPU training smoke test completes in CI (run #121).
- [x] Confirm synthetic evaluation completes in CI (TP=10, FP=0, TN=10, FN=0; fixture-only result).
- [x] Confirm sdist and wheel build completes in CI (run #121).
- [x] Verify push and PR-triggered runs both pass on exact head `eb1e5aeab558a076ccd39f9f773eefc63a88d95f`.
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

**Current blocker:** none in Compute Phase B. Runs #121 (`47155416894`, push) and #122 (`47155426402`, pull request) both passed all steps on head `eb1e5aeab558a076ccd39f9f773eefc63a88d95f`. This includes dependency installation, Ruff lint/format, installed third-party dependency audit (no known vulnerabilities found), licence inventory, pytest (14 passed), CPU training, synthetic evaluation (TP=10, FP=0, TN=10, FN=0 on the 20-case synthetic fixture), and source/wheel builds.

**Audit note:** pip-audit emitted a recommendation to hash-pin the fully pinned inventory. The current audit is passing, but dependency hash locking remains a supply-chain hardening follow-up; it is not represented as complete.

**Next task:** Phase 0 review and documentation are implemented. Verify the current hardening changes with CI on the final commit: strict input schema, trusted-artifact opt-in, non-executable rule drafts, context-window indexing, no-user-content handling, and rounded threshold boundary. Address any regressions before marking Phase 0 complete. Do not jump to Phase 1 until the Phase 0 acceptance gate is met.

## Checklist maintenance rules

- Never tick an item merely because code was written.
- A failing or skipped gate remains incomplete.
- Link evidence in the same item or in the relevant changelog entry.
- If evidence becomes stale after code changes, change the item to `[?]` until rerun.
- Do not erase completed history; record reversals/regressions with dates.
- Keep this file, ROADMAP.md, PLAN.md, and CI architecture status consistent.
