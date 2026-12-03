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
- Dataset schema v1.0.0 with provenance, generation metadata, immutable public source IDs, per-turn trust boundaries, and four-way labels passed push #277/PR #278 (37 tests) on head `71ede39cc2582dd6c98b40b7c5ae4382a980eda6`.
- Group-level split manifest, seed/parent/duplicate/label integrity validation, canonical frozen-test hashing, deterministic group-stratified assignment, and optional root-source holdout passed push #343/PR #344 on code head `28449d8f9a45a1df0cd09fa9970d6c5146d7a1fb`. The final documentation head `184844b18a90d8f9cb65b0869e3c47848b4a84cb` also passed push #359/PR #360 (55 tests).
- All CI steps passed; 55 tests passed on both code and final documentation heads. Latest run #359/#360: 55 passed (push 2.03s; PR 1.64s), no known dependency vulnerabilities, and licence inventory, training/evaluation, and package builds passed.
- The manifest records split strategy, seed, test/validation fractions, cross-source names, and group-to-split assignments. Group variants cannot be assigned independently. No actual dataset split manifest or frozen test set exists yet.
- `docs/DATASET_SPLITS.md` describes the contract. The split builder uses validated records; no external data has been imported.
- Proposed label policy is in `docs/LABEL_POLICY.md`; it is not yet frozen/accepted. Review it before external sample annotation or actual split-manifest creation.
- Preliminary candidate research is in `docs/DATASET_RESEARCH.md`; Wambosec preview audit is in `docs/WAMBOSEC_SAMPLE_AUDIT.md`; jcanode review is in `docs/JCANODE_REVIEW.md`. No external data has been downloaded or imported.
- Wambosec revision `071ee17` remains on hold: generator/model/prompt/seed details are not disclosed, and preview labels mix instruction hijacking with harmful/dual-use requests.
- jcanode revision `61fbe35` remains on hold: source list includes Alpaca CC BY-NC 4.0, Dolly CC BY-SA 3.0, and OpenAssistant Apache-2.0; its README's ToxiGen-removal claim conflicts with visible `toxigen_` preview IDs, and the hosted viewer reports split-schema cast errors.
- Immediate next task: review/accept or revise the proposed label policy, then complete pinned sample and source-rights audits. No external import or training until rights, privacy, label, generation, and lineage gates pass.
- Do not merge PR #7 or alter PR #5/#6.
## Required end-of-session handoff

Update `CHECKLIST.md`, `CHANGELOG.md`, and `DECISIONS.md` when applicable. Report the branch, head SHA, PR status, CI run and result, evidence, next task, and any approval boundary. Keep the PR draft and unmerged unless I explicitly authorize otherwise.

Start by verifying the repository and reading its canonical documents. Then continue.
