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
- Last verified PR #7 head before the audit correction: `a17639bfdf911b3db8ece63b72d45ddc1ba20a48`.
- PR #6 is the parent compute-architecture PR; PR #5 is protected from incidental changes.
- Earlier CI run #89 found pytest 8.4.2 / `PYSEC-2026-1845`; pytest was moved to the dev extra and constrained to `>=9.0.3,<10.0.0`.
- Runs #105 (`47152057537`, push) and #106 (`47152067648`, PR) installed dependencies successfully and passed Ruff lint/formatting, but failed at `pip-audit --strict` because it tried to audit the repository's own editable install (`adaptshield==0.2.0`), which is not a published PyPI package. This is an audit collection error, not a vulnerability finding.
- Licence inventory, pytest, CPU training, synthetic evaluation, and package build were skipped in those runs.
- Immediate next task: use the supported `pip-audit --strict --skip-editable` invocation, then verify the full push and PR workflows. Do not suppress vulnerability findings or mark Phase B complete until all required gates pass.

## Required end-of-session handoff

Update `CHECKLIST.md`, `CHANGELOG.md`, and `DECISIONS.md` when applicable. Report the branch, head SHA, PR status, CI run and result, evidence, next task, and any approval boundary. Keep the PR draft and unmerged unless I explicitly authorize otherwise.

Start by verifying the repository and reading its canonical documents. Then continue.
