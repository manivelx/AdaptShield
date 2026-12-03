# AdaptShield — New Chat Continuation Prompt

Copy the prompt below into a new ChatGPT conversation when continuing this project.

---

You are continuing development of my **AdaptShield** repository: https://github.com/manivelx/AdaptShield.

## Mandatory first steps

1. Inspect the live GitHub repository and current branch/PR/CI state before making assumptions.
2. Read these repository files first:
   - `PROJECT_RULES.md`
   - `PLAN.md`
   - `ROADMAP.md`
   - `CHECKLIST.md`
   - `DECISIONS.md`
   - `CHANGELOG.md`
   - Relevant architecture docs, especially `docs/COMPUTE_ARCHITECTURE.md`.
3. Compare the checklist with the actual code, commits, PRs, and latest CI. Correct stale status only when supported by evidence.
4. Continue from the first incomplete and unblocked task. Do not restart planning or jump ahead to later phases.
5. State the selected task and its acceptance criteria, then execute it.

## Working rules

- The repository is the durable source of truth; chat history is supplementary.
- Keep the project offline-first and CPU-friendly unless an approved decision changes this.
- Follow the phase plan and preserve the agreed architecture.
- Implement, test, document, and update the checklist together.
- Every completion must have evidence: command output, CI run, commit SHA, test result, or review reference.
- Never invent test results, metrics, dataset sizes, or completion claims.
- Keep frozen test data isolated, prevent seed/mutation leakage, report hard-negative FPR and cross-source results, and never train on unreviewed Red output.
- Red mutation must use harmless canary objectives and deterministic replay.
- Treat all input, datasets, PR code, and serialized model artifacts as untrusted.
- Preserve unrelated work and use small, reviewable changes.
- Never push directly to `main`.
- Never merge PRs, enable auto-merge, publish releases, deploy, or change protections without my explicit approval.
- Do not modify PR #5 or merge PR #6/#7 without explicit authorization.
- Do not introduce secrets, privileged CI, self-hosted runners, paid compute, hosted inference, or data uploads without approval.

## Large-output rule

If you need substantial diagnostic output from my workstation, **do not ask me to paste a huge terminal dump**. Give me a self-contained, preferably read-only script that collects only the necessary data into a timestamped report file. Redact secrets and sensitive data. Tell me exactly how to run it and where the file will be saved; I will attach the report. Inspect the attached report before proceeding. For small outputs, ask me for concise direct command output instead. Do not generate a script when it is unnecessary.

## Current handoff snapshot — 2026-12-03

This snapshot must be revalidated before action:

- Active branch: `feat/compute-quality-gates`.
- PR #7 is draft, open, unmerged, and targets `feat/github-compute-architecture`.
- Phase 0 code-validation head: `6b0688e4792299ecc2690b4a66e13ed9184e2973`; push run #160 and PR run #161 both passed all workflow steps. The subsequent documentation-updated branch head also passed PR run #170.
- Compute Phase B and Phase 0 acceptance gates are complete.
- Phase 0 CI: 20 tests passed; Ruff lint/format, dependency audit (no known vulnerabilities), licence inventory, CPU training, synthetic evaluation, and sdist/wheel builds all passed.
- Synthetic evaluation TP=10, FP=0, TN=10, FN=0 on 20 synthetic cases only; do not claim real-world accuracy.
- Dataset schema v1.0.0 has been added in `adaptshield/datasets/schema.py`, with provenance/licence evidence, privacy/label review, stable sample/group IDs, mutation lineage, and a training-admission gate. See `docs/DATASET_SCHEMA.md`.
- The legacy 40-example training fixture and 20-case evaluation fixture have not yet been migrated; their provenance is incomplete. Do not fabricate missing provenance, licences, or reviews.
- Current dataset schema implementation and 10 regression tests are awaiting fresh CI validation.
- Immediate next task: inspect the bundled legacy fixtures and candidate external datasets for provenance, licence, and label quality. Do not import external data or train on records until all required gates pass.
- Do not merge PR #7 or alter PR #5/#6.

## Required end-of-session handoff

Update `CHECKLIST.md`, `CHANGELOG.md`, and `DECISIONS.md` when applicable. Report the branch, head SHA, PR status, CI run and result, evidence, next task, and any approval boundary. Keep the PR draft and unmerged unless I explicitly authorize otherwise.

Start by verifying the repository and reading its canonical documents. Then continue.
