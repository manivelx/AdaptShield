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
13. What data licence and permission basis applies to any retained ToxiGen-derived text? The official ToxiGen Hub card requires a data-access form and does not display a clear dataset licence; the upstream repository describes the material as research-use. Please provide the applicable dataset terms and attribution notice, not only the ToxiGen code/package licence.
