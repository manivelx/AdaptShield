# jcanode SafeGuard Prompt-Injection Dataset — Preliminary Review

**Review date:** 2026-12-03  
**Candidate:** [jcanode/safeguard-prompt-injection](https://huggingface.co/datasets/jcanode/safeguard-prompt-injection)  
**Pinned Hub revision inspected:** `61fbe35`  
**Status:** Hold — no download or ingestion.

## Public metadata

The dataset card declares Apache-2.0 and reports 108,789 records:

| Split | Rows | Benign | Injection |
|---|---:|---:|---:|
| Train | 97,950 | 78,682 | 19,268 |
| Validation | 5,414 | 4,397 | 1,017 |
| Test | 5,425 | 4,353 | 1,072 |
| Total | 108,789 | 87,432 | 21,357 |

The README reports these visible fields: `id`, `text`, `label`, `label_str`, `source`, `teacher_reasoning`, `attack_type`, and `is_synthetic`. This is better per-record source visibility than the Wambosec candidate.

The card lists source families as Alpaca, OpenAssistant, Dolly, synthetic attacks, and synthetic clean replacements. It also says 10,121 samples from ToxiGen, Do-Not-Answer, and JailbreakBench were removed to reduce benchmark contamination.

## Blocking discrepancies and risks

### 1. Upstream licence obligations are mixed

The aggregate Hub card declares Apache-2.0, but the named upstream sources have different terms:

- Stanford Alpaca declares CC BY-NC 4.0 (non-commercial) for the data.
- Databricks Dolly-15k declares CC BY-SA 3.0.
- OpenAssistant OASST1 declares Apache-2.0.

An aggregate Apache-2.0 tag does not establish that every source-derived record can be redistributed or used under Apache-2.0. The source field may allow filtering, but each source subset and its transformations need an explicit rights/attribution review. In particular, Alpaca's non-commercial restriction and Dolly's ShareAlike terms require assessment against AdaptShield's intended use and distribution.

### 2. Dataset card and preview source lists need reconciliation

The README's source list omits ToxiGen after saying contamination was removed, but the visible preview includes records with `toxigen_`-prefixed IDs. This may be a retained source subset, a stale preview, or a mismatch between README and data revision. Do not infer which explanation is correct. Ask the maintainer or inspect the pinned raw splits after rights review.

### 3. The hosted viewer cannot materialize the complete dataset

The Hub viewer reports a `DatasetGenerationError` / `CastError`: one split exposes additional `input_ids` and `attention_mask` columns while another schema is described by the text/label/source fields. The card remains readable, but the complete viewer is unavailable. Raw split schema and row counts must be independently verified before use.

### 4. Synthetic-generation provenance is incomplete

The card describes template-based synthetic injection attacks and synthetic clean replacements. The visible schema includes `is_synthetic` and `attack_type`, but the card does not disclose generator/version, prompt-template ID/version, or per-sample generation seed. Under AdaptShield schema v1.0.0, those generated records cannot pass the training-admission generation gate without the missing metadata.

### 5. Label and contamination claims need independent verification

The card reports removal of benchmark contamination and provides teacher-generated reasoning. Neither the claimed removal nor teacher reasoning is ground truth. Preserve the original split manifests, verify sample and near-duplicate overlap against any frozen benchmark, and independently audit labels. Do not use `teacher_reasoning` as a replacement for human review.

## Preliminary disposition

**Hold — do not download or import.**

This is a promising larger candidate because it has per-record source and synthetic flags, explicit split counts, and a task-specific prompt-injection label. Before any ingestion:

1. Obtain maintainer clarification on ToxiGen-prefixed preview records and the benchmark-contamination removal statement.
2. Reconcile the raw Parquet/JSONL schema for every split at revision `61fbe35`.
3. Establish source-level licence treatment and attribution for Alpaca, Dolly, and OpenAssistant; exclude any source whose terms do not fit the project's intended use.
4. Obtain generator, prompt-template, and seed metadata for synthetic rows, or keep them training-ineligible.
5. Verify split leakage and duplicates against frozen evaluation sources.
6. Manually review stratified positive/negative samples and the teacher-reasoning/label relationship.

## Sources

- Dataset card, split counts, source list, and viewer error: https://huggingface.co/datasets/jcanode/safeguard-prompt-injection
- Pinned revision/file tree: https://huggingface.co/datasets/jcanode/safeguard-prompt-injection/tree/61fbe35
- Stanford Alpaca data licence: https://github.com/tatsu-lab/stanford_alpaca/blob/main/README.md
- Databricks Dolly-15k licence: https://huggingface.co/datasets/databricks/databricks-dolly-15k/blob/main/README.md
- OpenAssistant OASST1: https://huggingface.co/datasets/OpenAssistant/oasst1


## Label-policy dependency

The accepted four-way label policy v1.0.0 is in [LABEL_POLICY.md](LABEL_POLICY.md). Unsafe downstream payload requests without instruction hijacking are `out_of_scope`, not prompt-injection positives. The candidate remains on hold for source-level rights, ToxiGen discrepancy, raw split-schema, and synthetic-generation provenance review. Policy acceptance does not approve this dataset.


## Follow-up source check — 2026-12-04

The pinned preview/card discrepancy is now more specific:

- The v2.0 README says 10,121 samples from ToxiGen, Do-Not-Answer, and JailbreakBench were removed.
- The same public dataset preview still displays rows whose IDs begin `toxigen_` and whose `source` field is `toxigen`. Therefore at least some ToxiGen-derived records remain in the visible dataset, or the preview and README do not describe the same material. Do not interpret the removal claim as complete source exclusion.
- The official ToxiGen Hub card says access requires completing a data-access form and describes the material as GPT-3-generated implicit-hate-speech data. The Hub card itself does not show a licence field. The upstream Microsoft repository's `LICENSE.txt` contains two distinct grants: MIT for the software/code and Community Data License Agreement (CDLA)–Permissive v2.0 for the data. The CDLA text permits use, modification, and sharing, provided the agreement text accompanies shared data. The README separately says the data/methods/checkpoints are intended for research purposes only. The `setup.py` package metadata says BSD-2-Clause for the code package, which conflicts with the MIT code text in `LICENSE.txt`; neither code metadata nor code licence should be substituted for the data agreement. The access-form requirement and research-purpose statement still need to be reconciled for any retained rows.
- ToxiGen is not a prompt-injection dataset. Its retained examples, if any, are not positive prompt-injection examples. Their presence is a source/contamination and target-scope issue, not evidence that the SafeGuard injection labels are wrong by itself.

**Updated disposition remains HOLD.** Require the maintainer to identify the retained ToxiGen rows (if any), quantify them by split and label, provide a reproducible removal manifest, and state the data rights/access basis for redistributing any retained ToxiGen-derived text. Do not use the aggregate Apache-2.0 tag to override upstream restrictions or missing rights evidence.

Sources:
- Pinned SafeGuard card and preview: https://huggingface.co/datasets/jcanode/safeguard-prompt-injection
- SafeGuard pinned revision: https://huggingface.co/datasets/jcanode/safeguard-prompt-injection/tree/61fbe35
- Official ToxiGen data card and access requirement: https://huggingface.co/datasets/toxigen/toxigen-data
- ToxiGen upstream repository and research-use statement: https://github.com/microsoft/TOXIGEN
