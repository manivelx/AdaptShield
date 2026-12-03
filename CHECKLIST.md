# AdaptShield Project Checklist

This is the live progress ledger. Update it whenever implementation, validation, CI, phase status, or project decisions change. Every checked item must have evidence.

**Status key:** `[x]` verified complete · `[ ]` not complete · `[!]` blocked/failing · `[?]` needs fresh verification.

## Session baseline (2026-12-03)

- [x] Confirm current work branch is `feat/compute-quality-gates` through PR #7 metadata.
- [x] Confirm PR #7 remains draft, open, unmerged, and targets `feat/github-compute-architecture`.
- [x] Confirm `ROADMAP.md` and `docs/COMPUTE_ARCHITECTURE.md` exist on the current PR branch.
- [x] Add canonical development workflow and continuation rules.
- [x] Add a project-wide checklist and new-chat continuation prompt.
- [!] PR #7 CI run #89 failed at dependency audit; details recorded below.
- [?] PR #7 PR-triggered run #90 and current branch status must be refreshed before the next code change.

## Phase 0 — Verify and harden existing prototype

- [x] Run existing pytest suite locally: 13 passed (recorded in prior validated session; rerun if code changes affect tests).
- [x] Run baseline training locally: 40 synthetic examples; output artifact created; network not required.
- [x] Run bundled synthetic evaluation locally: 20 cases; TP=10, FP=0, TN=10, FN=0. This is a pipeline fixture result only, not a real-world benchmark.
- [ ] Review detector, API, model loading, and generated rule-draft semantics against the current code.
- [ ] Document exact input schema, threshold behaviour, context-window behaviour, and signal semantics.
- [ ] Define trusted model-artifact handling and reject untrusted joblib/pickle artifacts where applicable.
- [ ] Meet the Phase 0 acceptance gate in ROADMAP.md.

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

- [x] Ruff lint/import checks passed on PR #7 run #89.
- [x] Ruff formatting check passed on PR #7 run #89.
- [x] Investigate PR #7 run #89 audit finding: pytest 8.4.2 was flagged as PYSEC-2026-1845; the advisory listed 9.0.3 as a fix.
- [x] Move pytest out of runtime requirements and update the development constraint to pytest>=9.0.3,<10.0.0.
- [x] Change CI audit to inspect the installed environment, including runtime and development dependencies, rather than only requirements.txt.
- [ ] Verify pytest 9 compatibility and rerun the complete dependency audit in CI.
- [ ] Confirm licence inventory completes.
- [ ] Confirm full pytest suite completes in CI.
- [ ] Confirm CPU training smoke test completes in CI.
- [ ] Confirm synthetic evaluation completes in CI.
- [ ] Confirm sdist and wheel build completes in CI.
- [ ] Refresh PR-triggered run #90 status.
- [ ] Meet Phase B acceptance gate.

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

**Blocker:** PR #7 CI run #89 (`47148373454`) failed at `pip-audit --strict -r requirements.txt`. Ruff lint and formatting passed. The audit reported pytest 8.4.2 / PYSEC-2026-1845 with fix version 9.0.3. All later steps were skipped.

**Next action:** inspect `requirements.txt`, `pyproject.toml`, and test compatibility; update the pytest constraint safely, run local checks where available, commit to `feat/compute-quality-gates`, and verify a fresh CI run. Do not mark Phase B complete until every required gate passes.

## Checklist maintenance rules

- Never tick an item merely because code was written.
- A failing or skipped gate remains incomplete.
- Link evidence in the same item or in the relevant changelog entry.
- If evidence becomes stale after code changes, change the item to `[?]` until rerun.
- Do not erase completed history; record reversals/regressions with dates.
- Keep this file, ROADMAP.md, PLAN.md, and CI architecture status consistent.
