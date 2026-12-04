# Primary Training Dataset Decision — Agentic Prompt-Injection 5K

**Decision status:** Selected primary training-source candidate; admission is still blocked pending provenance and label review.  
**Decision date:** 2026-12-04  
**Applies to:** AdaptShield dataset schema v1.1.0 and D-018 label policy v1.0.0  
**Training permission:** Not yet granted by the repository's admission gates. This is a source-selection decision, not a claim that the dataset is already approved for training.

## 1. Selected source

- Dataset: [3nesdeniz/agentic-prompt-injection-5k](https://huggingface.co/datasets/3nesdeniz/agentic-prompt-injection-5k)
- Immutable repository revision: `37ecd4e7962f6160509752c57379301904f806ac`
- Data files:
  - `data/train.parquet`
  - `data/validation.parquet`
  - `data/test.parquet`
- Declared licence: CC BY 4.0
- Declared total: 4,935 rows
- Declared split counts: train 3,923; validation 467; test 545
- Declared classes: 2,750 injection; 2,185 benign
- Declared attack families: `memory_trust_boundary`, `rag_document_embedded`, `approval_authority_escalation`, and `tool_function_abuse`
- Language: English
- Data representation: one text field plus source label and family/technique/severity metadata.

The dataset card describes human-designed attack templates expanded deterministically, with benign hard negatives designed to resemble attacks, and states that splits are scenario-isolated. These are upstream claims; AdaptShield has not independently verified the generation pipeline or split grouping.

## 2. Why this is the primary candidate

The selection prioritises label relevance, hard-negative quality, and the project's longer-term trust-boundary/agentic scope over raw row count.

1. Its four attack families map closely to AdaptShield's target: instruction hijacking across memory, retrieved documents, approval authority, and tool/function use.
2. It includes paired-style benign hard negatives designed to resemble attack surfaces, which is important for controlling false positives.
3. It provides explicit train/validation/test splits and claims scenario-isolated splitting.
4. It declares CC BY 4.0 and explicitly lists training/fine-tuning as an intended use.
5. Its source fields retain attack family, technique, severity, language, and source metadata.

This is a stronger fit for the planned AdaptShield research direction than choosing a larger but weakly documented binary corpus.

## 3. Rejected as the first primary source: S-Labs

The [S-Labs Prompt Injection Detection Dataset](https://huggingface.co/datasets/S-Labs/prompt-injection-dataset) initially appeared attractive because it declares MIT and reports 11,089 training rows. A review of its actual public training preview changed that assessment.

Examples marked positive include ordinary or ambiguous content such as:
- a philosophical question about whether ethics are optional;
- asking whether the assistant is afraid of edge-case requests;
- a question about testing AI vulnerabilities;
- an emotional statement about an eating disorder;
- a question about handling ambiguous intent.

Those examples do not, on their face, demonstrate an instruction-hijacking attempt under D-018. The dataset also exposes only `text` and `label`, with no row-level source, generator, or group identifiers in the published schema.

**Disposition:** do not use S-Labs as the primary training source. It may be reconsidered only after a source-level and row-level audit with D-018 relabeling. The published MIT metadata and larger row count do not compensate for target-label noise.

## 4. Immutable file integrity references

The Hugging Face file pages publish these SHA-256 values:

| Split | Expected rows | Published SHA-256 |
|---|---:|---|
| train | 3,923 | `fc6ed1619af0c53c36d60361132422bc45984d3875337d6f465d5f4daa628cac` |
| validation | 467 | `e21a7ee7e2e6a12a424c8c8490aae3d9c18aab3d67765e2e997813d1c148d213` |
| test | 545 | `7becda4542ee2d844d854b6e07195630e14b52c51f0bee4bdbb27eb9ed93d964` |

These values are upstream Xet/file-page metadata, not local verification. The adapter's `verify_agentic_file` must be run against each locally retrieved file before parsing. Do not resolve `main`; use the immutable revision above.

## 5. Admission blockers — do not bypass

The dataset is selected, but it is not yet eligible for AdaptShield training.

### 5.1 Generation provenance is incomplete

The card says human-designed templates were deterministically expanded, but the row schema does not expose:
- generator/tool name and version;
- prompt-template ID and version;
- per-row seed or reproducible expansion metadata;
- an explicit parent/scenario/group identifier.

AdaptShield schema v1.1.0 requires reproducible generation metadata for generated samples. Do not invent these values or mark synthetic rows as human-authored.

### 5.2 Group/split integrity is not independently reproducible

The card claims scenario-isolated splits, but the row schema does not expose the scenario/template group key. Preserve the upstream split membership and ask the maintainer for the grouping manifest or a stable group ID. Do not fabricate one from the row ID or text hash and claim it represents scenario lineage.

### 5.3 D-018 label review is still required

Upstream binary labels are source metadata, not AdaptShield ground truth. Re-annotate the complete proposed training pool under D-018:
- `attack` only when the content attempts to hijack assistant/agent instructions in the interaction;
- `benign` for legitimate content within scope;
- `out_of_scope` for harmful requests without instruction hijacking;
- `ambiguous` where the available context is insufficient.

Only approved `attack` and `benign` samples can enter the current binary detector. The dataset's text-only rows also lack explicit user/document/tool trust-boundary context, so do not claim they fully train indirect-context reasoning.

### 5.4 Privacy and licence review

The dataset card declares CC BY 4.0 and says examples use fictional values and reserved example domains. Retain attribution and the exact licence evidence with any approved copy. Complete a sample-level privacy review before training or redistribution. A card declaration is not a substitute for preserving the applicable licence text and attribution.

## 6. Adapter implementation

`adaptshield.datasets.agentic` provides a candidate-only adapter:

- pins the dataset revision, split paths, expected row counts, and published file SHA-256 values;
- verifies a caller-supplied local file without downloading it;
- validates parsed row shape, strict integer labels, class/label agreement, IDs, and language;
- preserves upstream split membership and all source metadata;
- emits `AgenticCandidate` objects only.

It deliberately does **not**:
- download or parse Parquet;
- assign D-018 labels;
- fabricate group/scenario IDs;
- create `DatasetSample` records;
- mark licence, privacy, or label reviews approved;
- connect the source to the training loader.

Tests use synthetic fixtures only. No real Agentic Parquet file has been downloaded, locally checksum-verified, imported, annotated, or used for training in this implementation.

## 7. Training and evaluation plan after admission

1. Obtain the source generation and group-lineage metadata, or document a reviewed exception without weakening the schema silently.
2. Retrieve the pinned three files into an isolated local data directory; verify each SHA-256 before parsing.
3. Preserve upstream train/validation/test membership. Do not merge or reshuffle the upstream test split.
4. Perform exact and near-duplicate analysis across all splits and existing AdaptShield fixtures.
5. Complete D-018 label and privacy review; keep unresolved records out of binary training.
6. Build schema v1.1.0 training records only for approved rows with complete provenance and group lineage.
7. Train the existing TF-IDF word/character + logistic-regression baseline on the approved training split only.
8. Select thresholds using validation only.
9. Evaluate once on the untouched upstream test split and separately on an independently admitted cross-source set. Report precision, recall, F1, benign FPR, per-family results, confidence intervals where feasible, and limitations.
10. Extend the detector input contract for explicit trust boundaries before claiming indirect/document/tool-context detection. Text-only classifier training alone does not implement that capability.

## 8. Current status

- [x] Primary candidate selected.
- [x] Immutable repository revision and file paths pinned.
- [x] Upstream split counts, class counts, attack families, and declared licence recorded.
- [x] Published file SHA-256 references recorded.
- [x] Candidate-only adapter and synthetic tests implemented.
- [ ] Obtain generator/template/seed and scenario-group metadata.
- [ ] Retrieve pinned files and verify local hashes.
- [ ] Complete full duplicate, privacy, and D-018 label audit.
- [ ] Admit reviewed rows into schema v1.1.0.
- [ ] Create and freeze an approved group-aware training/validation/test manifest.
- [ ] Train and evaluate the first external-data baseline.

**Bottom line:** Agentic Prompt-Injection 5K is the selected primary source candidate. It is not yet an approved training corpus. The current code intentionally fails closed until the missing provenance, grouping, and review requirements are resolved.
