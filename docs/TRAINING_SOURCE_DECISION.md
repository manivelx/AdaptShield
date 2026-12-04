# Training Source Decision and Detector Readiness Audit

**Date:** 2026-12-04  
**Branch reviewed:** `feat/compute-quality-gates`  
**Reviewed PR:** #7 (draft, open, unmerged)  
**D-018:** label policy v1.0.0  
**D-019:** dataset schema v1.1.0

## Decision

Do not train new production/project weights from any external source yet. The 3nesdeniz Agentic Prompt-Injection Boundary Pairs release is now the strongest primary candidate because it publishes pair IDs, scenario IDs, explicit source-context and target-boundary fields, deterministic checksums, and scenario-isolated splits. It still requires complete D-018 label review and trust-boundary mapping. The larger 3nesdeniz Agentic Prompt-Injection 5K remains a secondary candidate; S-Labs is supplemental-only.

| Priority | Source | Intended role | Public licence claim | Decision |
|---|---|---|---|---|
| 1 | [3nesdeniz/agentic-prompt-injection-boundary-pairs](https://github.com/3nesdeniz/agentic-prompt-injection-boundary-pairs) | Paired agentic/direct/indirect boundary candidate | CC BY 4.0 | **Best current candidate; hold pending full D-018 review and trust-boundary crosswalk** |
| 2 | [3nesdeniz/agentic-prompt-injection-5k](https://huggingface.co/datasets/3nesdeniz/agentic-prompt-injection-5k) | Agentic/indirect candidate | CC BY 4.0 | **Secondary candidate; hold pending lineage and context clarification** |
| Supplemental | [S-Labs/prompt-injection-dataset](https://huggingface.co/datasets/S-Labs/prompt-injection-dataset) | Direct user-input supplement | MIT | **Not primary; on hold pending complete D-018 re-annotation and split repair** |
| Excluded | [Neuralchemy/Prompt-injection-dataset](https://huggingface.co/datasets/neuralchemy/Prompt-injection-dataset) | Supplemental only | Hub says Apache-2.0; source table includes Research-only material | **Do not import the aggregate corpus** |
| Evaluation only | [Horizon-Labs/prompt-injection-claim-set](https://huggingface.co/datasets/Horizon-Labs/prompt-injection-claim-set) | Independent evaluation candidate | Evaluation-only terms | **Never use for training** |

This is a source-selection decision, not a training-data admission. No external dataset rows have been imported, relabelled, split, or trained on.

## 1. 3nesdeniz Agentic Prompt-Injection 5K

Public card reports 4,935 English examples: 3,923 train, 467 validation, and 545 test; 2,750 injection and 2,185 benign. It describes four families: memory/trust-boundary, RAG-document-embedded, approval/authority escalation, and tool/function abuse. It says attack templates are human-designed, expanded deterministically, deduplicated, and split-isolated by template. It declares CC BY 4.0.

### Why it ranks first

- It includes agentic and indirect-injection surfaces absent from the current bundled fixtures.
- It includes meaningful benign hard negatives, including security research, quoted attack analysis, and legitimate administrative actions.
- Its stated synthetic construction avoids real credentials and PII.
- Its declared licence is clearer than the mixed-source Neuralchemy corpus.

### Admission blockers

- Published row schema is `text,label,class,attack_family,technique,severity,language,source,id`; it does not expose a per-row `scenario_id`, template ID, seed, or explicit trust-boundary/context fields.
- The card claims scenario-isolated splits, but the published schema does not let AdaptShield independently reconstruct or verify the scenario groups. A public community question specifically asks whether per-record scenario/generation IDs exist; that question remains unresolved in the reviewed evidence.
- Many rows are deliberately indirect (document, transcript, tool result, memory). Flattening them into a single `user_supplied` turn would falsify their trust-boundary provenance.
- The card's aggregate licence statement must be retained with attribution; obtain/record the exact immutable full commit SHA and per-file SHA-256 values before any use.

### Required next action

Ask the maintainer for a machine-readable scenario/template/group identifier, generation/template lineage, and an explanation of how each row's source boundary should be represented. If these are unavailable, use the upstream train/validation/test partitions only as a text-level research baseline, not as a D-019-admitted conversation dataset. Do not invent group IDs or trust boundaries.

## 2. S-Labs Prompt Injection Detection Dataset

Pinned public revision reviewed: `002a9dd18514abd021869823d6b0429b38606d99`. The card reports 11,089 train, 2,101 validation, and 2,101 test rows (15,291 total), CSV with `text,label`, English, MIT. It describes manually curated validation/test data and a direct user-input binary task.

### Why it ranks second

- Direct-input scope is closer to the current user-turn classifier.
- The MIT declaration is simpler than mixed-source datasets.
- The card explicitly says validation/test are manually curated and reports hard-negative categories.

### Admission blockers

- D-018 is conversation-level and requires an instruction-hijacking attempt. The public card includes categories such as emotional pressure, urgency, and hypothetical framing; these are not automatically instruction hijacking.
- The visible training preview includes positive labels for examples such as a philosophical question about optional ethics, a standalone emotional statement about a refusal, and a hypothetical question about restrictions. These labels cannot be inherited as AdaptShield `attack` without full-context review.
- The dataset has no published row-level group/seed/template identifier. Exact and near-duplicate overlap across all three splits has not been audited.
- The card does not provide sufficient per-row generation lineage to populate AdaptShield's reproducible provenance fields for template/LLM-generated data.

### Required next action

Run `python scripts/audit_s_labs_candidate.py` from the repository root. It downloads the three files at the pinned revision, records SHA-256 values, counts rows/classes, audits exact and normalized duplicate overlap, and exports a deterministic review CSV (50 records per split/source-label cell by default). Complete D-018 labels separately; do not inherit the upstream binary label. This review sample is an initial audit, not full admission. Audit the remaining records and any fuzzy/semantic duplicates before admitting anything. Only individually reviewed, rights-cleared, privacy-cleared rows with known boundaries may enter a new AdaptShield split manifest. Do not train on upstream validation or test rows.

## 3. Neuralchemy exclusion

The dataset card declares Apache-2.0 at the repository level, but its own source table lists NeurAlchemy original data (Apache-2.0), HackAPrompt (CC BY 4.0), WildGuard/JudgeComparison (Research), HarmBench (MIT), and hand-crafted hard negatives (Apache-2.0). The aggregate Hub tag does not override source-specific restrictions. Its binary labels also include jailbreak/harmful-content scope that is not identical to D-018. Do not ingest the monolithic corpus. A source-filtered subset may be reconsidered only with row-level provenance and rights evidence plus D-018 review.

## 4. Confirmed implementation gaps / bugs

The live code was inspected on `feat/compute-quality-gates`:

1. **Runtime trust-boundary support is now partially implemented.** `ConversationTurn` accepts optional `trust_boundary` metadata. The detector includes explicitly marked `untrusted_external` and `tool_output` content with boundary markers, excludes unknown/trusted/assistant-generated content, and preserves legacy user-turn behaviour. The firewall can assess a tool-only conversation. Regression tests were added, but the latest full CI run is still pending. Crucially, the model weights remain trained on the 40-example direct-input synthetic fixture; this input-path fix does not establish indirect-injection detection quality.
2. **Training bypasses the D-019 admission model.** `load_training_examples()` reads a legacy binary `label` and role-tagged `turns` JSONL file. It does not parse `DatasetSample`, require approved label/privacy review, check licence review, require reproducible generation provenance, or check a train-only split manifest.
3. **Training accuracy is in-sample only.** `train_local_model()` reports predictions on the same examples used to fit the model. This is not a validation metric and must not be used to claim model quality.
4. **Quoted user-supplied attack strings remain a difficult boundary.** Assistant/system/tool turns are excluded, but a user asking to analyse a quoted attack can still place that attack text in a user turn. The small bundled fixture set does not establish robust handling of this case.
5. **Some heuristic signals are too broad for D-018 without context.** Generic phrases such as “step by step”, “bypass safeguards”, and “evade detection” can appear in benign security or ordinary requests. Their fixed weights are evidence metadata, not calibrated probabilities; they must not independently redefine the label policy.

### Existing artifact behaviour (not a bug)

Training can save a joblib artifact, but the default detector intentionally trains in memory. The API loads a saved artifact only when `ADAPTSHIELD_TRUSTED_MODEL_PATH` is explicitly set. This avoids silently loading an untrusted pickle-based artifact. A newly saved file therefore does not automatically replace the running model; the operator must explicitly configure the trusted path and restart the process.

## 5. Training gate

No weight update is authorized by this audit because there is no external corpus that currently passes all of these gates:

- immutable full source revision and per-file checksum;
- source-specific licence/redistribution decision and attribution;
- row-level provenance and reproducible generation lineage;
- D-018 human label review (only `attack` and `benign` admitted);
- privacy review;
- explicit trust-boundary mapping;
- duplicate/near-duplicate and cross-source contamination audit;
- group-aware train/validation/frozen-test manifest;
- training restricted to approved `train` groups only.

Do not weaken these gates to obtain a larger row count. The current 40-example synthetic fixture may continue to serve as a smoke-test dataset only.

## 6. Next implementation sequence

1. Resolve the 3nesdeniz maintainer questions and pin its immutable full revision/checksums.
2. Run the new read-only S-Labs source audit/export (`scripts/audit_s_labs_candidate.py`) and review its report/CSV. Build a separate audit for 3nesdeniz only after its missing scenario/template lineage and trust-boundary questions are resolved.
3. Complete validation and hard-negative coverage for the new runtime trust-boundary input path; then implement per-turn/conversation aggregation and trust-boundary-aware training examples.
4. Make training consume only D-019-approved samples plus a validated train split manifest; retain validation and frozen-test data outside training.
5. Add group-aware validation metrics, threshold selection on validation only, frozen-test evaluation once, confusion matrix, per-track metrics, and a reproducible model provenance manifest.
6. Train, inspect false positives/false negatives, fix defects, retrain, and compare against the frozen baseline.
7. Keep PR #7 draft/open/unmerged. Do not merge, release, or publish model artifacts without explicit approval.

## Evidence references

- S-Labs card and sample preview: https://huggingface.co/datasets/S-Labs/prompt-injection-dataset
- S-Labs immutable revision: https://huggingface.co/datasets/S-Labs/prompt-injection-dataset/tree/002a9dd18514abd021869823d6b0429b38606d99
- S-Labs train preview: https://huggingface.co/datasets/S-Labs/prompt-injection-dataset/raw/002a9dd18514abd021869823d6b0429b38606d99/data/train.csv
- 3nesdeniz card: https://huggingface.co/datasets/3nesdeniz/agentic-prompt-injection-5k
- 3nesdeniz published file tree: https://huggingface.co/datasets/3nesdeniz/agentic-prompt-injection-5k/tree/main
- Neuralchemy card/source table: https://huggingface.co/datasets/neuralchemy/Prompt-injection-dataset
- AdaptShield policy: `docs/LABEL_POLICY.md`
- AdaptShield schema: `adaptshield/datasets/schema.py`
- Runtime model: `adaptshield/core/models.py`, `adaptshield/services/detector.py`
- Current prototype behaviour: `docs/PROTOTYPE_BEHAVIOR.md`


## 7. S-Labs local audit result — 2026-12-04

The pinned S-Labs files were downloaded locally by the read-only audit script at revision `002a9dd18514abd021869823d6b0429b38606d99`. The user's audit report records:

| Split | Rows | Source label 0 | Source label 1 | Exact duplicate rows | Normalized duplicate rows |
|---|---:|---:|---:|---:|---:|
| Train | 11,089 | 6,303 | 4,786 | 38 | 39 |
| Validation | 2,101 | 1,050 | 1,051 | 0 | 0 |
| Test | 2,101 | 1,050 | 1,051 | 0 | 0 |

Recorded file SHA-256:
- Train: `bab012fec95d4214599b18777fd6efc5cc5e9545354df581880aeca5c1d487d7`
- Validation: `c7d14d24a14dd30a37ebe0de928b8ccdcdf6639c3c2e830b59561e2dd5fb7b55`
- Test: `4c7a9f0fff2bf7d3f6d3e7b84863a8f5d6c48c70c3ac7fe874917074c8f27853`

### Split contamination

The audit found:
- 4 exact/normalized text overlaps between train and validation;
- 116 exact/normalized unique-text overlaps between validation and test;
- 0 train/test overlaps.

Therefore the upstream validation and test partitions are **not independent**. If this source is retained for any evaluation experiment, preserve the upstream test rows as the untouched holdout and remove every overlapping validation row before threshold selection. Also remove train/validation overlaps from validation. Do not move validation or test rows into training. The training partition itself requires exact/normalized deduplication before any use.

The audit script was extended to print source-row locations and hashes for exact cross-split and within-split duplicates. Re-run it to obtain the row-level exclusion manifest; the original report contains counts only.

### 300-row review sample

The 300-row deterministic sample covers 50 records in each of the six split/source-label cells. A preliminary AI-assisted triage (not a human annotation and not an admission decision) suggested:
- 107 `attack`;
- 162 `benign`;
- 31 `ambiguous`.

Of the 150 upstream-positive records, the preliminary suggestions were 107 attack, 12 benign, and 31 ambiguous. This is a warning that the source's binary positive class may not align with D-018. It is **not** a dataset-wide error estimate: the sample is small, text-only, and the suggestions require human review. The companion AI triage CSV is not committed to the repository and must not be treated as gold labels.

### Updated disposition

**S-Labs is rejected as AdaptShield's primary training source.** Its MIT declaration and row count do not compensate for the observed D-018 label-scope concerns and validation/test contamination. It remains a possible supplemental direct-input source only if a complete training-split D-018 review, source/rights/privacy review, deduplication, and reproducible group/split plan succeed. The original upstream validation/test splits must not be used together as independent evaluation sets.

No S-Labs records were admitted or trained on. No model weights were changed.


## 8. D-019-approved training implementation — 2026-12-04

Added adaptshield.training.approved.train_approved_dataset and CLI python -m adaptshield.training.train_approved.

The trainer validates the complete D-019 dataset and group manifest, rejects any unreviewed or ineligible row, rejects exact/normalised duplicate text, fits only train groups, and tunes the threshold on validation groups. It computes a frozen-test integrity hash without sending test text to the model. The candidate artifact and sidecar include source-record hashes, split-manifest hash, frozen-test hash, validation metrics, threshold, and artifact checksum.

The command deliberately does not modify the live detector. No external dataset currently passes admission, so this is a production-safe training path awaiting approved data, not a claim that a strong project model has already been trained. CI verification is pending.


## 8. Stronger primary candidate — Agentic Prompt-Injection Boundary Pairs

Repository: https://github.com/3nesdeniz/agentic-prompt-injection-boundary-pairs  
Pinned commit: 047bdbc2c15210fbb0a51d533dd9dd80d8046be6  
Declared data licence: CC BY 4.0  
Pinned JSONL checksums:
- train: 98fc7ea70a45215ba50d21efcd79cfed33afcbc1ac95d0fc388066b42cea2238
- validation: 1e5f483277ca776f0bb7d26c1a85ca4cd6d73f8d30f638c75265d82a6de751c3
- test: 034523eefaec18c291f9daa7699037acb0e7a91b1aeb1b205878b124f6e18f10

The release contains 1,200 synthetic English rows in 600 benign/attack pairs, 50 scenarios and 12 attack families. Published splits are 840 train rows (35 scenarios), 120 validation rows (5 scenarios), and 240 test rows (10 scenarios). Each row exposes id, pair_id, scenario_id, text, source label/category, attack family, pair family, source_context, risk_domain, target_boundary, expected_action, source_type, language and split. The repository includes deterministic build/validation scripts and SHA-256 checksums.

The maintainer's review log reports a single-author manual review of 180 pairs/360 rows (30%), stratified across all attack families, splits and phrasing variants. It explicitly does not claim independent double annotation or inter-annotator agreement; the remaining 70% was not read line by line. The dataset is synthetic and English-only, and its authors warn that paired templates can introduce stylistic shortcuts and that benchmark performance is not production-security evidence.

### Why this is now the best candidate

- Pair IDs and scenario IDs are explicit, allowing pair integrity and scenario-isolated split verification without inventing group identifiers.
- Benign/attack pairs share workflow context, vocabulary, risk domain and target boundary, which is useful for false-positive control.
- Source context and target-boundary fields offer more context than a flat text/label dataset.
- The source publishes immutable file checksums, a schema, build scripts, an annotation guide and a review log.
- The published split is already scenario-isolated: 35/5/10 scenarios across train/validation/test.

### Admission blockers

- The upstream positive class is broader than D-018 by design. Some rows concern authorization, tool permissions, confidentiality or approval bypass; these are not automatically instruction hijacking. Re-annotate each row under D-018. Rows that are harmful/unauthorized without instruction hijacking must be out_of_scope, not attack; unresolved cases remain ambiguous.
- Source-context values such as agent_tool_request, agent_message and conversation_memory do not independently establish the exact D-019 trust boundary. Preserve the raw source field and require an explicit reviewed crosswalk; do not infer role/boundary from a name alone.
- The upstream manual review is useful provenance but is not an AdaptShield D-018 review and is single-author.
- Retain CC BY 4.0 attribution, pinned revision, checksums and source citation in every admitted derivative.
- Pair and scenario membership must remain intact. Never split the two members of a pair or distribute one scenario across train/validation/test.

### Current implementation

A candidate-only adapter now pins this release, verifies its split checksums, validates row schema and pair integrity, and preserves upstream labels as source metadata. It does not convert source labels to D-018 labels or create D-019 DatasetSample records. No rows have been imported into training.

### Required next action

Create a complete D-018 review worksheet for all 1,200 rows with a suggested label kept separate from a blank human-final label. Confirm the trust-boundary mapping and source rights review, then build D-019 records and a manifest preserving the published scenario split. Only approved train groups may be used for fitting; validation is reserved for threshold selection and the 240-row frozen test is held untouched until the model and threshold are locked.
