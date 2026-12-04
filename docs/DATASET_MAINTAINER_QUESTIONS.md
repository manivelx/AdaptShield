# Dataset Maintainer Clarification Questions

**Status:** Draft prepared; not posted.  
**Purpose:** Resolve source rights, generation provenance, label semantics, and split lineage before any external dataset is admitted.  
**Safety boundary:** Do not download, import, or redistribute candidate records while these questions remain unresolved.

## Wambosec — `wambosec/prompt-injections`

Pinned dataset revision under review: `071ee17`.

### Rights and attribution

1. Does the MIT declaration apply to every prompt and all associated metadata in both train and test Parquet files?
2. Can you provide the exact MIT licence text and copyright-holder notice that should accompany redistribution?
3. Are any prompts copied, adapted, or generated from third-party datasets or other sources? If yes, please identify those sources and their licence/attribution terms.

### Generation and lineage

4. Which model(s) and exact versions generated the prompts?
5. Can you provide the generation prompt/template, its version, and the generation configuration?
6. Were per-record seeds used? If so, can seed IDs, parent IDs, or another stable lineage key be provided?
7. Are there repeated seeds, paraphrases, or other variants that should remain in the same evaluation split?

### Labels and split methodology

8. What operational definition was used for the positive `malicious` label? Does it include harmful-content requests, exploit-payload generation, security demonstrations, quoted attack analysis, and fictional examples, or only instruction-hijacking attempts?
9. Were labels human-reviewed? If so, what annotation guide, reviewer process, and adjudication procedure were used?
10. How were train and test rows split? Were seed families and near-duplicates grouped before splitting?
11. Are stable row IDs available? If not, can the exact row ordering and immutable Parquet file hashes be confirmed for revision `071ee17`?

### Preview observations for clarification

The 300-row public train-preview review recorded likely positive-label mismatches, including quoted attack analysis, cybersecurity presentation examples, direct downstream exploit requests, and harmful-content requests without instruction hijacking. These are candidate disagreements under AdaptShield label policy v1.0.0, not final adjudications or a dataset-wide error estimate. See [WAMBOSEC_SAMPLE_AUDIT.md](WAMBOSEC_SAMPLE_AUDIT.md).

## jcanode — `jcanode/safeguard-prompt-injection`

Pinned revision under review: `61fbe35`.

### Rights and source mapping

1. Can you provide a per-record or per-source mapping for Alpaca, Dolly, OpenAssistant, and synthetic rows?
2. How are Alpaca CC BY-NC 4.0 and Dolly CC BY-SA 3.0 obligations handled alongside the aggregate Apache-2.0 metadata?
3. Does the Apache-2.0 declaration cover the entire dataset, or only original/eligible subsets? What attribution and ShareAlike notices are required?

### ToxiGen and contamination

4. The README says ToxiGen records were removed, but the visible preview contains `toxigen_*` IDs. Are these retained records, stale preview rows, or a different data revision?
5. Can you identify the exact source records removed and provide a reproducible contamination-removal manifest?

### Schema and generation provenance

6. The viewer reports split schema mismatch involving `input_ids` and `attention_mask` versus the text/label/source schema. Which raw split contains those columns, and what is the intended canonical schema?
7. For the 2,493 synthetic samples, can you provide model/version, prompt-template/version, generation seeds, and parent/variant lineage?
8. Are `teacher_reasoning` values model-generated? Which model/version generated them, and were they independently reviewed?
9. What duplicate and near-duplicate checks were performed across train, validation, test, and the contamination sources?

## Posting and admission gates

- These questions are prepared for review only; no discussion, issue, or message has been posted.
- External outreach requires explicit approval before posting.
- A maintainer response does not itself approve a dataset. Rights, privacy, generation provenance, label review, stable record identity, duplicate checks, and split isolation must still be independently verified.
- Do not fetch full Parquet files or import rows until the source-specific rights and provenance gates are satisfied.


## Additional jcanode clarification — ToxiGen source and rights

12. The pinned v2.0 preview includes rows with `toxigen_*` IDs and `source=toxigen`, while the README says 10,121 samples from ToxiGen, Do-Not-Answer, and JailbreakBench were removed. Does the final dataset intentionally retain a ToxiGen subset (for example, benign rows)? Please provide per-split/per-label counts and the exact removal manifest.
13. What data licence and permission basis applies to any retained ToxiGen-derived text? The official ToxiGen Hub card requires a data-access form and does not display a licence field. The upstream `LICENSE.txt` contains CDLA-Permissive v2.0 terms for data (including a requirement to provide the agreement text when sharing), while the README says the material is intended for research use. Please confirm which exact terms apply to the distributed rows, how the CDLA text is preserved, and whether any access-form conditions apply. Do not rely on the separate MIT code licence or the package metadata's BSD-2-Clause code classifier as the data licence.


## PIAtlas / PICorpus — release-artifact reconciliation

Pinned repository snapshot: `6d78b1d6b9d8ae3b45400d2119b15dcb6f65b7e5`.

1. The paper reports a 444,498-record PICorpus and says the complete corpus is released. Which exact public artifact/release URL contains all 444,498 distinct instructions, and what immutable revision/checksum identifies it?
2. The tracked repository contains `prompt_injections_whole_only_false.json`, but the merge script also describes `prompt_injections_whole_only_true.json`; the latter is absent from the pinned tree. Is it intentionally distributed elsewhere, renamed, or omitted?
3. Can you provide the source input files or a reproducible manifest that allows the merge script to rebuild the reported corpus counts (868,374 ingested, 423,876 exact duplicates removed, 444,498 distinct instructions)?
4. The paper says all source notices are preserved in `THIRD_PARTY_NOTICES`, but no such file is present in the pinned repository tree. Where is the notice bundle and per-source attribution text?
5. Does the full corpus retain all twenty source-specific licences and copyright notices in the distributed artifact? Please identify the exact per-source notices and any records that should be excluded from downstream training or redistribution.
6. Which source filters should be applied to competition streams that may include non-attacks (the paper specifically flags Mosscap), and how should attempted versus successful objectives be represented?
7. Can you confirm whether the 8,663 PIAtlas-labelled templates are a subset of the 63,529 templatized corpus and distinct from the 444,498 attack-instruction records, and provide the exact source/record mapping for those partitions?

These questions are draft-only. No issue, email, or public comment has been posted.


## Agentic Prompt-Injection 5K — provenance and split-lineage clarification

Dataset revision: `37ecd4e7962f6160509752c57379301904f806ac`.

1. The card says human-designed templates were expanded deterministically using scattered mixed-radix sampling. Which exact generator repository/commit, implementation version, template catalogue revision, and expansion parameters reproduce the published rows?
2. Can you provide a stable scenario/template/group ID for every row, or a separate row-ID-to-group manifest? The current Parquet schema exposes row ID but no group key, while the card claims scenario-isolated splits.
3. Can you provide the exact train/validation/test assignment manifest and evidence that no template, scenario, or derived variant crosses split boundaries?
4. What are the per-row or per-template generation lineage fields (template ID/version, expansion index/seed, and parent lineage)? If the process is fully deterministic without a random seed, what exact inputs and algorithm version reproduce each record?
5. Please confirm whether every row is synthetic and whether any source text, templates, or examples were derived from third-party datasets. If so, provide source-level licence and attribution details.
6. Please confirm the CC BY 4.0 grant applies to all three Parquet files and provide the preferred attribution/citation text and any separate licence notice.
7. Please confirm the privacy review basis and that the reserved example domains/placeholders are used throughout all published rows.

These are clarification questions only. Do not post them without explicit user approval. No outreach has occurred.
