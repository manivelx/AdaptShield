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
- Phase 0 and Compute Phase B acceptance gates are complete.
- Dataset schema v1.0.0 baseline passed push #189 and PR #190 (30 tests). It was then extended with required generation provenance, immutable public-source revisions, and stable public source-record IDs; fresh CI for these latest changes is pending.
- Schema files: `adaptshield/datasets/schema.py`, `adaptshield/datasets/__init__.py`, tests in `tests/test_dataset_schema.py`, documentation in `docs/DATASET_SCHEMA.md`.
- The training admission property requires approved label/privacy/licence review and reproducible generation metadata. LLM/template samples without generator/version, prompt-template ID/version, and seed remain ineligible. Public samples require pinned source revision and stable source-record ID.
- Preliminary candidate review is in `docs/DATASET_RESEARCH.md`; Wambosec preview audit is in `docs/WAMBOSEC_SAMPLE_AUDIT.md`. No external data has been downloaded or imported.
- Wambosec revision `071ee17` is the first audit candidate, but its LLM generator/model/prompt/seed details are not disclosed, so it is not training-eligible under the current schema. jcanode requires raw split and upstream licence review. BIPIA is a future indirect-injection evaluation candidate; Tensor Trust is held pending dataset rights.
- Immediate next task: verify the latest schema extension on push and PR CI. Then perform a pinned, stratified Wambosec audit and jcanode source/licence review. Do not import or train on external data until rights, privacy, label, generation, and lineage gates pass.
- Do not merge PR #7 or alter PR #5/#6.
## Required end-of-session handoff

Update `CHECKLIST.md`, `CHANGELOG.md`, and `DECISIONS.md` when applicable. Report the branch, head SHA, PR status, CI run and result, evidence, next task, and any approval boundary. Keep the PR draft and unmerged unless I explicitly authorize otherwise.

Start by verifying the repository and reading its canonical documents. Then continue.
