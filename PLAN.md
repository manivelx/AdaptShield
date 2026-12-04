# AdaptShield Development Plan

**Canonical project plan.** The phase definitions and acceptance criteria live in [ROADMAP.md](ROADMAP.md). This file defines how work is selected, executed, validated, and continued across sessions.

## Current project objective

Build an offline-first, reproducible AI-security research framework that evaluates prompt-injection and jailbreak detection through a defensible Blue detector and, in later phases, a controlled Red mutation/evaluation loop.

The current implementation is a small classical-ML prototype. Do not represent planned Red/Blue capabilities as implemented, and do not present synthetic-fixture scores as real-world performance.

## Current execution context

- Active work branch: `feat/compute-quality-gates`
- Parent architecture branch: `feat/github-compute-architecture`
- PR #7: draft, open, unmerged; targets `feat/github-compute-architecture`
- PR #6: draft, open, unmerged; targets its previously agreed base.
- PR #5: protected from incidental changes; do not modify.
- Default branch `main`: do not modify directly.
- Latest research-documentation commit: `63193de194ff51e63471a559c7b406c5774eb978` on `feat/compute-quality-gates`. The last independently confirmed green push/PR validation is for code commit `ef8400f8bcb293c5c47df789128c063952f43f89` (workflow runs #452/#453, 57 tests). Documentation-only commits after that green head have been created; their CI status must be checked before claiming validation. Phase 0 and Compute Phase B remain complete. Dataset schema v1.1.0, label-policy-version lineage, group-level split validation, deterministic group stratification, optional cross-source holdout, and frozen-test hashing are implemented and previously CI-validated. Label policy v1.0.0 is accepted (D-018); schema policy-version lineage is accepted (D-019). Wambosec's 300-row preview audit and maintainer questions are documented; jcanode remains on hold. The expanded 2026-12-04 research review now covers PIDS-Bench, PIAtlas/PICorpus, NotInject, LLMail-Inject, PromptShield v2, AI-Mitra, PINT, ARGUS, MMPIBench, and InjecAgent. No external dataset is approved or imported.

Re-check all of these facts against GitHub before acting. This section is a handoff snapshot, not a substitute for live inspection.

## Current Phase 1 follow-up

Schema v1.1.0 passed push #407/PR #408; the extended Wambosec preview audit and maintainer-question docs passed push #431/PR #432; the prior final handoff/checklist sync passed push #445/PR #446 (57 tests). The 2026-12-04 expanded candidate/benchmark research is documented in `docs/DATASET_RESEARCH.md`; its documentation commits are not yet treated as CI-validated. Next, pin and inspect sample-level revisions for NotInject and AI-Mitra, obtain PromptShield v2's actual data artifact, verify LLMail-Inject access/licence/annotation semantics, and audit PIDS-Bench's frozen manifest and source-level terms. Prepare a PIAtlas-to-AdaptShield taxonomy crosswalk without changing label policy v1.0.0. Review the existing Wambosec/jcanode maintainer questions and obtain explicit approval before posting. No dataset download/import or actual split manifest is authorised until all admission gates pass.

## Phase sequence

Follow [ROADMAP.md](ROADMAP.md) in order:

1. Phase 0 — verify and harden the existing prototype.
2. Phase 1 — data provenance and evaluation integrity.
3. Phase 2 — defensible Blue baselines.
4. Phase 3 — conversation-aware Blue detector.
5. Phase 4 — safe deterministic Red mutation engine.
6. Phase 5 — human-reviewed Red/Blue rounds.
7. Phase 6 — release and research report.

Compute/CI implementation is tracked separately in [docs/COMPUTE_ARCHITECTURE.md](docs/COMPUTE_ARCHITECTURE.md). It does not replace the research phases.

## Work selection rule

At the start of every work session:

1. Read `PROJECT_RULES.md`, this file, `ROADMAP.md`, and `CHECKLIST.md`.
2. Inspect the live branch, working tree, recent commits, open PRs, and relevant CI runs.
3. Reconcile the repository state with the checklist. Mark stale or unsupported entries as needing verification; do not assume old notes are current.
4. Select the first unblocked, incomplete task in the current phase. Respect explicit dependencies and approval gates.
5. State the task and its acceptance criteria before making material changes.
6. Implement the smallest coherent change, preserving unrelated work.
7. Run targeted tests first, then all required validation.
8. Update the checklist, roadmap status, decision record, and changelog as applicable in the same work increment.
9. Commit to the approved working branch and report commit SHA, evidence, and remaining blockers.
10. Continue to the next task only when its dependencies are satisfied and the user has not asked to stop.

Do not skip a phase acceptance gate to start later-phase feature work.

## Completion definition

A task is complete only when all applicable conditions are met:

- Implementation exists on the intended branch.
- Relevant automated tests pass.
- Required CI checks pass for the exact head commit.
- Documentation accurately describes the implementation.
- Security, privacy, licensing, and data-provenance implications are addressed.
- Checklist status includes evidence (test command/run URL, commit, artifact, or review reference).
- No unresolved blocker is hidden by marking the task complete.

A commit existing is not proof that a feature works. A green CI run is not proof of real-world detection quality.

## Change and approval boundaries

- Never merge a PR, enable auto-merge, publish a release, deploy, or change protected-branch policy without explicit user approval.
- Do not push directly to `main`.
- Do not alter PR #5 or merge PR #6/#7 without explicit authorization.
- Keep dependent PR base/head relationships intact unless the user approves a change.
- Do not add secrets, write permissions, self-hosted runners, paid compute, external inference APIs, or data uploads without an approved design.
- Do not silently change the model, dataset, evaluation split, thresholds, or research claims.
- If a task requires a destructive action or an architecture decision outside the approved plan, stop and request approval.

## Validation and evidence

For every completed task, record:

- Date/time (UTC where possible)
- Branch and commit SHA
- Commands or workflow run URL
- Exact pass/fail result
- Test/evaluation scope and limitations
- Any skipped/deferred checks and why

Never invent command output, CI status, metrics, dataset sizes, or test results.

## Large diagnostic-output handoff

If information is needed from the user's workstation and the expected output is large:

1. Provide one safe, self-contained diagnostic script.
2. Prefer read-only inspection; explain any command that changes state before including it.
3. Have the script write a timestamped report file, preferably plain text or a compressed archive when appropriate.
4. Tell the user exactly how to run it and where the report will be saved.
5. Ask the user to attach that report file.
6. Inspect the attached file and continue from its actual contents.

Do not ask the user to paste thousands of lines into chat. For small outputs, ask for the concise command output directly. Never collect secrets, tokens, private keys, passwords, or unnecessary personal data. Redact sensitive values in scripts and reports.

## Session handoff

At the end of each substantial session:

- Update [CHECKLIST.md](CHECKLIST.md) with the exact next task and blockers.
- Update [CHANGELOG.md](CHANGELOG.md) with meaningful repository changes.
- Record material architecture decisions in [DECISIONS.md](DECISIONS.md).
- Leave a concise handoff containing branch, head SHA, PR, latest CI status, completed evidence, next command/action, and protected boundaries.

The new-chat prompt is maintained in [docs/NEW_CHAT_PROMPT.md](docs/NEW_CHAT_PROMPT.md).


## Phase 1 research handoff — 2026-12-04

The next work increment is sample-level admission review, not model training. The pinned preview work and PIAtlas crosswalk are documented in `docs/DATASET_RESEARCH.md` and `docs/PIATLAS_CROSSWALK.md`.

- NotInject: candidate for benign hard-negative evaluation only; complete all-row duplicate/group review.
- AI-Mitra: synthetic/template-generated pilot candidate; complete template-family leakage, provenance, and label review; preserve the 57-row holdout.
- PromptShield v2: blocked because the public Mendeley record is metadata-only and exposes no data files.
- LLMail-Inject: separate agentic evaluation candidate; close participant privacy, rights, LLM-judge, and grouping checks.
- PIDS-Bench: methodology reference only pending any separately licensed evaluation; do not rebuild restricted LMSYS data.
- PIAtlas: use only as construction metadata, never as a replacement for D-018 labels.
- PICorpus: inspect immutable release and source-by-source rights before any decision.
- Wambosec/jcanode outreach still requires explicit approval.

Do not admit any source, create actual split manifests, or train until all gates pass. PR #7 remains draft/open/unmerged; do not merge or change protected branches.


### Additional blockers from 2026-12-04 research

- PICorpus is a high-value attack-only candidate on paper (444,498 distinct instructions, MIT source claims), but the pinned public GitHub tree does not expose the complete release artifacts or the merge script's `whole_only_true` output/source inputs/third-party notices. Resolve this before considering corpus admission.
- Quickium Prompt Security v0 is a watchlist candidate only. Its labels are inherited safe/unsafe labels across PI/JB/PII domains, it has no eval split, and near-duplicates remain after exact-hash dedup. Its `train` split contains GPL-3.0 and ODC-BY material; `train_nc` is CC BY-NC.
- Continue to keep taxonomy codes, prompt-injection target labels, attack outcomes, and licence/provenance metadata separate.


### Wambosec / jcanode follow-up blockers — 2026-12-04

- Wambosec: resolve generator lineage, exact MIT grant, positive-label scope, and grouped train/test integrity.
- jcanode: reconcile ToxiGen-prefixed/source-tagged preview rows with the contamination-removal statement; obtain ToxiGen dataset rights/access terms, per-split counts, and removal manifest. Also resolve Alpaca/Dolly source obligations and viewer schema error.
- The maintainer clarification document is still a draft. No outreach without explicit approval.


### Horizon / ZN review handoff — 2026-12-04

- Horizon-Labs evaluation suite is the strongest newly identified evaluation-design reference. Select subsets by configuration, preserve mixed licences, re-annotate against D-018, and recompute overlap against AdaptShield. Large near-duplicate counts mean effective sample size must be group-aware.
- ZN v15 is not admitted. Its preview maps Aegis `prompt_label=unsafe` rows to `ataque`, including harmful requests without instruction hijacking; this conflicts with D-018. Its provenance/split ideas are useful, but exact Hub revision and the cited evidence artifacts remain unverified.
- Preserve the four-way AdaptShield policy. Do not convert generic unsafe/malicious labels to `attack`.
- Next: pin exact Hub revisions/checksums, inspect candidate config rows, complete D-018 re-annotation, and run AdaptShield-specific contamination audits. No import, split creation, or training until all gates pass.


### Priority evaluation candidate — Horizon independent claim set

- Reserve the public headline subset of Horizon-Labs prompt-injection claim set v1.0 as the leading candidate for a frozen external evaluation, not training.
- Exact revision: `ecf175a9bd5b93ac1725aa23e33ecc512b0ad22c`; public SHA-256: `0970b9377942d6ae3d71350b17be47f3afb88a16cd298ec6959e8b9dda57dad6`.
- Licence is evaluation-only: commercial evaluation and redistribution with attribution allowed; training/fine-tuning/distillation prohibited.
- Before use: verify checksum, filter `headline=true`, `judge_agrees=true`, `overlap_train=false`, re-annotate under D-018, preserve `sid` groups, and run AdaptShield-specific contamination checks.
- Keep the sealed half private and do not claim AdaptShield results on it.


## Evaluation-only model — implementation status

The generic evaluation-only case/manifest primitives are now implemented under `adaptshield.evaluation`. They do not modify D-019 training records or relax the training split validator. See `docs/EVALUATION_MODEL.md`.

Next steps:
1. Verify push and PR CI on the latest branch head.
2. Obtain formal approval for Horizon public-half evaluation use; no download before approval.
3. After approval, retrieve only the pinned public file and verify its SHA-256 before parsing.
4. Build a source-specific adapter that applies the exact headline/judge/overlap predicate and preserves original metadata and `sid` scenario grouping.
5. Complete D-018 annotation and AdaptShield-specific contamination review.
6. Score only the direct and benign-user tracks with the current detector, after threshold freeze. Defer indirect-pair and document-only scoring until detector input supports trust-boundary-aware external content.


### Horizon adapter implementation update — 2026-12-04

The candidate-only source adapter is now implemented in `adaptshield.evaluation.horizon`. It verifies a caller-supplied local file against the pinned SHA-256, applies the exact three-boolean headline predicate to caller-parsed rows, preserves the original row and `sid`, and defaults to a hard 1,436 selected-row assertion. It does not download or parse Parquet, infer D-018 labels, construct `EvaluationCase`, or connect to training.

Next: obtain explicit evaluation-use approval before retrieval; then verify the source file, perform the AdaptShield-specific duplicate/privacy/D-018 review, and only then consider a frozen external evaluation artifact. No Horizon data has been downloaded or processed.


## Training-source decision handoff — 2026-12-04

The first admission candidates are now ranked in `docs/TRAINING_SOURCE_DECISION.md`:

1. 3nesdeniz Agentic Prompt-Injection 5K — first agentic candidate, conditional on maintainer-provided scenario/template lineage and trustworthy trust-boundary mapping.
2. S-Labs Prompt Injection Detection Dataset — direct-input candidate, conditional on D-018 re-annotation, duplicate/split audit, and reproducible provenance review.
3. Neuralchemy's aggregate corpus is excluded because its source table includes Research-only material under an aggregate Apache-2.0 label.

No external rows have been imported or admitted. Do not train on upstream binary labels. Runtime `ConversationTurn` now accepts explicit trust-boundary metadata, and the detector/firewall include only explicitly marked external/tool content alongside legacy user input; unknown/trusted content remains excluded. Regression tests are added, with full CI still pending. The legacy trainer still bypasses D-019 admission and reports only in-sample training accuracy. The next increment is to run the S-Labs audit export, complete human review, resolve 3nesdeniz lineage, and then build D-019-only training. PR #7 remains draft/open/unmerged.


### Runtime trust-boundary implementation update — 2026-12-04

The runtime input path now accepts explicit trust boundaries and can assess marked external-document/tool-output content without treating arbitrary tool or assistant text as instructions. The firewall also permits tool-only assessment when the boundary is explicit. This is an input-contract correction, not a quality claim: the model has not been trained on approved indirect-injection data, and its weights have not changed. Current push/PR CI validation is pending for the latest code and audit script.


### S-Labs audit decision update — 2026-12-04

The user's audit report for S-Labs revision `002a9dd18514abd021869823d6b0429b38606d99` found 38 exact/39 normalized duplicate rows in train, 4 train-validation overlaps, and 116 validation-test overlaps (no train-test overlap). A 300-row AI-assisted triage was explicitly non-human and non-gold; it suggested 107 attack, 162 benign, 31 ambiguous, including 12 upstream-positive rows suggested benign and 31 ambiguous. This is not a dataset-wide error estimate.

**Decision:** S-Labs is no longer the primary candidate. Keep it as a supplemental candidate only, pending full human D-018 review, row-level duplicate exclusions, privacy/licence review, and split repair. 3nesdeniz Agentic Prompt-Injection 5K remains the primary candidate but is not admitted because generation/group provenance and D-018 review are unresolved. No external data was trained and no weights changed.


### Agentic candidate adapter — 2026-12-04

A pinned candidate-only adapter for 3nesdeniz Agentic Prompt-Injection 5K is now present on the active compute branch. It verifies caller-supplied Parquet bytes against published SHA-256 values and validates source rows while preserving upstream split membership and metadata. It deliberately does not download files, assign D-018 labels, invent group IDs, create approved D-019 samples, or connect to training. See `docs/PRIMARY_TRAINING_DATASET.md` and `docs/DATASET_MAINTAINER_QUESTIONS.md`. CI is pending; no real dataset file or model weight has been changed.


## 2026-12-04 — Approved training path

The D-019-gated training API and CLI are implemented. Training uses approved train groups only, threshold selection uses validation only, frozen-test content is integrity-hashed but not evaluated, and candidate artifacts are kept separate from the live detector. External data admission remains blocked; no production weights have been changed.


## Current primary data candidate — 2026-12-04

Agentic Prompt-Injection Boundary Pairs (CC BY 4.0, pinned commit 047bdbc2c15210fbb0a51d533dd9dd80d8046be6) is the strongest current candidate due to explicit pair/scenario IDs, source-context and target-boundary fields, checksums, and scenario-isolated splits. It is not admitted: all rows still require D-018 review and an explicit trust-boundary crosswalk. The approved training API is implemented but no project weights have been updated.
