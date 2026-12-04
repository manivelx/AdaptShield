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

## Current handoff snapshot — 2026-12-04

Revalidate live GitHub state before acting:

- Active branch: `feat/compute-quality-gates`; PR #7 remains draft/open/unmerged and targets `feat/github-compute-architecture`.
- Latest research-documentation commit: `63193de194ff51e63471a559c7b406c5774eb978` on `feat/compute-quality-gates`. The last independently confirmed green push/PR runs are #452 (`47171839915`) and #453 (`47171855442`) on code commit `ef8400f8bcb293c5c47df789128c063952f43f89`; the subsequent documentation commits still require CI-status verification.
- No known dependency vulnerabilities; Ruff lint/format, licence inventory, CPU training, synthetic evaluation, and package builds passed.
- Dataset schema v1.1.0 with label-policy-version lineage is CI-verified. Label policy v1.0.0 is accepted (D-018). Group-level split validation, deterministic stratification, cross-source holdout, and frozen-test hashing are implemented; no actual split manifest exists.
- Wambosec revision `071ee17`: three consecutive train-preview pages (300 rows) reviewed under policy v1.0.0. This is non-random/non-stratified/train-only; candidate label disagreements are recorded in `docs/WAMBOSEC_SAMPLE_AUDIT.md`. No data was downloaded.
- Wambosec and jcanode remain on hold. Maintainer questions are drafted in `docs/DATASET_MAINTAINER_QUESTIONS.md`; no message has been posted. Obtain explicit approval before external outreach.
- Expanded research now documents PIDS-Bench, PIAtlas/PICorpus, NotInject, LLMail-Inject, PromptShield v2, AI-Mitra, PINT, ARGUS, MMPIBench, and InjecAgent in `docs/DATASET_RESEARCH.md`. No source is approved for ingestion.
- **Next task:** pin and inspect NotInject/AI-Mitra sample revisions; verify PromptShield v2's downloadable artifact; confirm LLMail-Inject access/licence/outcome metadata; inspect PIDS-Bench frozen files and source terms; draft a PIAtlas taxonomy crosswalk without changing label policy. Obtain explicit approval before posting Wambosec/jcanode maintainer questions. Do not download/import records or create actual split manifests.
- Do not create actual split manifests until a source passes rights, privacy, provenance, label, and duplicate/split-leakage review.
- Do not merge PR #7 or alter PR #5/#6.
## Required end-of-session handoff

Update `CHECKLIST.md`, `CHANGELOG.md`, and `DECISIONS.md` when applicable. Report the branch, head SHA, PR status, CI run and result, evidence, next task, and any approval boundary. Keep the PR draft and unmerged unless I explicitly authorize otherwise.

Start by verifying the repository and reading its canonical documents. Then continue.


## Latest continuation update — 2026-12-04

- Latest dataset preview and rights follow-up is recorded in `docs/DATASET_RESEARCH.md`.
- PIAtlas crosswalk draft: `docs/PIATLAS_CROSSWALK.md`. It is taxonomy metadata only; accepted D-018 label policy is unchanged.
- NotInject data files pinned at `9fdfe4368fc43c592e601f8fc6217de7c777f9e7`; benign-only hard-negative evaluation candidate.
- AI-Mitra card revision `82baf561be4496f6e38620d33fe9ffdfc7d8d706`; train file commit `6eae6ae`, test file commit `4afe44d1b4ef9ecc65efeae3076416691e4d03de`. Raw preview reveals repeated template families; 57-row hand-authored holdout remains separate. No admission.
- PromptShield v2 is metadata-only on Mendeley; no public files to inspect.
- LLMail-Inject is a separate agentic evaluation candidate. Its annotation reasons and objective flags distinguish attempts from completed outcomes; privacy/rights/judge/grouping review remains pending.
- PIDS-Bench v3 manifest and source rights are verified; data is research/non-commercial, and LMSYS text is withheld.
- PICorpus full record/provenance/licence review remains open.
- No bulk dataset archive saved locally or copied into AdaptShield; public sample records viewed through source previews only. No data import, training, real split manifest, or maintainer outreach. Keep PR #7 draft/open/unmerged and preserve PR #5/#6.


## Additional research findings — 2026-12-04

- PIAtlas taxonomy is pinned to repository commit `6d78b1d6b9d8ae3b45400d2119b15dcb6f65b7e5`, taxonomy blob `d4ea3cd52534d33ee272841643ee6baa876cb616`. Crosswalk: `docs/PIATLAS_CROSSWALK.md`.
- PICorpus paper reports 444,498 distinct instructions, 63,529 templates, and 8,663 construction-labelled templates, with MIT-licensed sources. However, the pinned public GitHub tree lacks the merge script's `whole_only_true` output, source inputs, and promised third-party notices. Read `docs/PICORPUS_RELEASE_AUDIT.md`; do not admit the full corpus until reconciled.
- Quickium Prompt Security v0 is pinned at card revision `8d67314bd5c08497ed1f20a62009bec58e7c5eb0` and is watchlist-only: safe/unsafe labels span PI/JB/PII/SAFE, no eval split, exact-only dedup, and mixed GPL/ODC/CC BY-NC obligations.


## Wambosec / jcanode update — 2026-12-04

- Wambosec remains HOLD for missing generator model/prompt/seed lineage, label-scope mismatch in a 300-row convenience preview, and unresolved licence grant.
- jcanode remains HOLD for mixed Alpaca/Dolly/OpenAssistant terms, viewer schema CastError, and ToxiGen-prefixed/source-tagged rows still visible despite the card's contamination-removal statement.
- Official ToxiGen card requires a data-access form; upstream `LICENSE.txt` has MIT code terms and CDLA-Permissive v2.0 data terms (include agreement text when sharing), while its README states research-use intent. jcanode's retained ToxiGen rows, access basis, and CDLA notice handling still need clarification.
- Updated `docs/JCANODE_REVIEW.md` and `docs/DATASET_MAINTAINER_QUESTIONS.md`. Questions are draft-only; no outreach.


- PICorpus release clarification questions are now in `docs/DATASET_MAINTAINER_QUESTIONS.md`; draft only, not sent. Obtain explicit approval before outreach.


## Latest continuation — Horizon and ZN candidate audit (2026-12-04)

- `docs/HORIZON_EVAL_SUITE_REVIEW.md`: 16 configurations / 24,773 rows, mixed per-config licences, large near-duplicate families, Horizon-model overlap flags, Qwen synthetic language caveats, and D-018 binary-vs-four-way mismatch. Use as an evaluation design reference; no monolithic import.
- `docs/ZN_CORPUS_REVIEW.md`: 23,699 rows, claimed group-aware MinHash splits and per-row provenance/licence. Critical mismatch: Aegis 2.0 `prompt_label=unsafe` rows appear as `ataque`, including harmful prompts without instruction hijacking. Do not inherit labels. Exact Hub commit/checksums and cited `evidence/v15/` artifacts still need verification.
- Do not equate unsafe/malicious/jailbreak labels with AdaptShield `attack`. D-018 is conversation-level; harmful requests without hijacking are `out_of_scope`.
- Next: pin exact Hub revisions and checksums; review selected Horizon configurations; re-annotate under D-018; perform AdaptShield-specific overlap checks. No import, training, or actual split manifest.

- Policy/schema header consistency was corrected: D-018 policy semantics remain v1.0.0; the active dataset schema is v1.1.0 and D-019 persists the policy version in completed label reviews. No label semantics changed.


## Highest-priority external evaluation candidate — 2026-12-04

- `docs/HORIZON_CLAIM_SET_REVIEW.md`: Horizon-Labs Prompt-Injection Claim Set v1.0 public half pinned at `ecf175a9bd5b93ac1725aa23e33ecc512b0ad22c`, SHA-256 `0970b9377942d6ae3d71350b17be47f3afb88a16cd298ec6959e8b9dda57dad6`.
- 1,472 public rows / 1,436 headline rows across 12 languages; 817 paired document scenarios, 191 direct attacks, 275 benign user messages, 153 benign docs. Private sealed half is not available.
- Evaluation-only licence permits commercial evaluation/redistribution with attribution; strictly prohibits training, fine-tuning, and distillation.
- Strongest current external evaluation candidate, not admitted yet. Verify hash, filter headline/judge/overlap flags, re-annotate under D-018, preserve `sid` pairs, and run AdaptShield-specific contamination checks before any scoring.


## Evaluation-only implementation handoff — 2026-12-04

- Added `adaptshield.evaluation` with case/turn/review/manifest models, source provenance, track trust-boundary checks, exact scenario membership validation, and canonical SHA-256 helpers.
- Clean/injected variants can share a scenario ID and have different D-018 labels; the existing training dataset schema and same-label split invariant were not changed.
- New docs: `docs/EVALUATION_MODEL.md`.
- Tests cover pairing, labels, exact membership, source revision/checksum/licence binding, review gates, deterministic hashes, and trust boundaries.
- Latest validated implementation head: `e0fc05f0f9823b856a09ae9b40b008b46fc226c1`; push run #550 and PR run #551 both passed all 12 workflow steps.
- No Horizon data download/import/annotation/scoring; no training/fine-tuning/distillation. The source remains unadmitted. Obtain explicit evaluation-use approval before local retrieval.


## Horizon adapter continuation — 2026-12-04

- Implemented `adaptshield.evaluation.horizon`: pinned source identity, local streaming SHA-256 verification, exact row predicate, 1,436 default count guard, category-to-track mapping, complete source metadata preservation, and original `sid` grouping.
- Adapter output is candidate-only. It does not assign D-018 `expected_label`, instantiate `EvaluationCase`, download data, or parse Parquet.
- Synthetic tests cover valid mappings, exact selection, duplicate IDs, strict boolean flags, missing fields, missing paired task context, count mismatch, and checksum verification.
- No Horizon data was downloaded/imported/annotated/scored. Formal project approval is still required before retrieval.
- Next task: run the repository test/lint/build CI on the adapter commit; inspect any failures and correct them without weakening the training invariants.
