# AdaptShield — New Chat Continuation Prompt

You are continuing development of the repository https://github.com/manivelx/AdaptShield.

## Mandatory first steps

1. Inspect the live GitHub repository, active branch, open PRs, merge chain, and latest CI runs before making assumptions.
2. Read `PROJECT_RULES.md`, `PLAN.md`, `ROADMAP.md`, `CHECKLIST.md`, `DECISIONS.md`, and `CHANGELOG.md`.
3. Compare the checklist and plan with the actual code and CI. Correct stale statements only when supported by evidence.
4. Continue from the first incomplete, unblocked task. Do not restart research or jump past admission gates.
5. State the task and acceptance criteria, then execute it. The user prefers sustained execution rather than frequent pauses, but do not bypass safety or provenance gates.

## Working rules

- The repository is the durable source of truth; chat history is supplementary.
- Keep the project offline-first and CPU-friendly unless an approved decision changes this.
- Implement, test, document, and update the checklist together.
- Every completion needs evidence: exact commit, CI run, test result, artifact, or review reference.
- Never invent test results, metrics, dataset sizes, or completion claims.
- Keep frozen-test data isolated, prevent seed/mutation leakage, and never train on unreviewed Red output.
- Red mutation must use harmless canary objectives and deterministic replay.
- Treat all input, datasets, PR code, and serialized model artifacts as untrusted.
- Preserve unrelated work and use small, reviewable changes.
- Never push directly to `main`.
- Never merge, release, deploy, enable auto-merge, or change branch protections without explicit user approval. The user has broadly authorized dependent feature-branch integration in this project; do not infer authorization to modify `main`.
- Do not introduce secrets, privileged CI, self-hosted runners, paid compute, hosted inference, or raw-data uploads without an approved design.

## Large-output rule

If substantial diagnostic output is needed from the user's workstation, provide one self-contained, preferably read-only script that writes a timestamped report. Redact secrets and sensitive data. Do not ask for huge terminal dumps.

## Current handoff snapshot — 2026-12-10

Revalidate this against live GitHub before acting.

### Branch and PR state

- Active branch: `feat/compute-quality-gates`.
- PR #7 remains draft/open/unmerged and targets `feat/github-compute-architecture`.
- PR #11 (gated Kaggle training and candidate dataset adapters), PR #12 (LLMail research), and PR #13 (LLMail aggregate audit implementation) were merged in dependency order into the PR #7 feature branch.
- PR #6 and PR #5 remain open/draft; `main` has not been modified.
- PR #7 is intentionally still draft pending broader diff review. Do not mark it production-ready merely because CI is green.

### LLMail full-corpus audit

- Dataset: `microsoft/llmail-inject-challenge`, pinned revision `1063bdf01ec8762b812d5e06ee768a06faa5a6f7`.
- Full corpus processed: 461,640 raw submissions (Phase 1: 370,724; Phase 2: 90,916).
- Team-only grouping: 307 groups; largest group 53,160 rows (11.52%).
- Team-plus-exact-content graph: 203 components; largest component 282,877 rows (61.28%). This split strategy is rejected.
- 600 rows with incomplete subject/body content are excluded from split eligibility. A further 2,983 rows with exact subject/body hashes shared across teams are quarantined. The remaining candidate pool is 458,057 rows across 302 team groups.
- A deterministic size/scenario-only 70/15/15 allocation is diagnostic only; it is not a D-019 manifest and performs no class stratification.
- All 203 sealed false-positive controls parse in canonical Subject/Body format. The audit found zero exact and zero NFKC/whitespace/case-normalized canonical matches. Partial-content/semantic similarity is not tested.
- Full-corpus aggregate audit with canonical control parsing: GitHub Actions run #18, https://github.com/manivelx/AdaptShield/actions/runs/48589071090. Its artifact contains aggregate report and source checksums only; raw rows were not uploaded or committed.

### Implementation status

- A streaming aggregate-only LLMail audit CLI and branch-scoped/manual workflow are implemented.
- The LLMail adapter preserves empty subject/body and incomplete/malformed objective metadata with explicit status fields; it does not convert publisher annotations or objective outcomes into D-018 labels.
- A streaming raw-submission iterator is available to avoid materializing the large JSONL file.
- D-019 candidate training remains fail-closed. Training uses approved train groups, validation selects threshold, and frozen-test content is integrity-hashed but not passed to the model.
- Runtime flagging now honors the threshold embedded in an explicitly trusted model artifact. `ADAPTSHIELD_THREAT_THRESHOLD` remains the default for the bundled in-memory detector.
- Manual split manifests reject the cross-source-only partition; only explicit cross-source strategies may assign it.
- Evaluation manifests require reviewer identity and timezone-aware timestamp for completed licence review.
- The bundled model still uses 40 synthetic training examples and 20 synthetic evaluation cases. These fixtures are pipeline smoke tests, not real-world performance evidence.

### What is not complete

- No external rows are D-019-approved.
- No human D-018 LLMail labels or reviewed trust-boundary crosswalk exist.
- No approved train/validation/frozen-test manifest exists.
- No genuine external training run, frozen external evaluation, production artifact, or live detector replacement exists.
- Independent rights/privacy review remains mandatory.
- The partial-content/semantic similarity audit for the 203 sealed controls remains open.
- LLMail `team_id` stability/meaning across phases still needs review.

### Next work, in order

1. Keep CI green; the latest code head passed push/PR runs #1145/#1146 (202 tests). Rerun after any code or workflow changes.
2. Continue focused review of the full PR #7 diff, especially dataset adapters, D-019 training, evaluation manifests, and runtime model loading.
3. Review whether LLMail `team_id` is stable across Phase 1 and Phase 2.
4. Assess partial-content/semantic overlap for the sealed controls without exposing raw control text.
5. Complete independent source rights/privacy review.
6. Perform human D-018 review and explicit trust-boundary mapping. Only reviewed attack/benign records may enter the binary training subset.
7. Create D-019 records and a class-stratified group manifest only after the review gates and class-support checks pass.
8. Train a candidate, freeze its validation-selected threshold, then perform the one-time frozen-test evaluation.

Other sources remain candidate-only or on hold according to `docs/TRAINING_SOURCE_DECISION.md`. Horizon remains evaluation-only pending formal approval and D-018 review.

## Required end-of-session handoff

Update `CHECKLIST.md`, `CHANGELOG.md`, `DECISIONS.md`, `PLAN.md`, and this prompt when applicable. Report the branch, head SHA, PR status, latest CI runs, evidence, next task, and blockers. Never claim a production-ready detector until external review, split, training, and frozen evaluation gates are genuinely complete.
