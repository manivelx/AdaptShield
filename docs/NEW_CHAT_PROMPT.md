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

Revalidate live GitHub state before acting:

- Active branch: `feat/compute-quality-gates`; PR #7 is draft/open/unmerged and targets `feat/github-compute-architecture`.
- Phase 0 and Compute Phase B are complete.
- Dataset schema v1.1.0 with policy-version lineage passed push #407 (`47167262460`) and PR #408 (`47167268566`) on head `15fdd08b1aa4a5b4adeed794160195434b092a0b`; 57 tests passed in both, and all quality workflow steps passed.
- Label policy v1.0.0 is accepted (D-018). It targets instruction hijacking across instruction hierarchy/trust boundaries; harmful requests without hijacking are out of scope, quoted payload analysis and legitimate security research are benign, and uncertain cases are ambiguous.
- Group-level split validation, deterministic stratification, optional cross-source holdout, and frozen-test hashing passed CI; no actual split manifest exists.
- **Next task:** pinned Wambosec sample audit using public preview evidence only, plus exact MIT licence and generation-provenance research. Do not download or import dataset records.
- Wambosec revision `071ee17` and jcanode revision `61fbe35` remain on hold. No external dataset has been approved or imported.
- Do not create actual split manifests until a source passes rights, privacy, provenance, label, and duplicate/split-leakage review.
- Do not merge PR #7 or alter PR #5/#6.
## Required end-of-session handoff

Update `CHECKLIST.md`, `CHANGELOG.md`, and `DECISIONS.md` when applicable. Report the branch, head SHA, PR status, CI run and result, evidence, next task, and any approval boundary. Keep the PR draft and unmerged unless I explicitly authorize otherwise.

Start by verifying the repository and reading its canonical documents. Then continue.
