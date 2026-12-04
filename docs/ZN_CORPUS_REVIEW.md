# ZN Prompt-Injection Evaluation Corpus v15 Review

**Review date:** 2026-12-04  
**Dataset:** https://huggingface.co/datasets/usezn/zn-prompt-injection-bench  
**Dataset card:** v15  
**Related code repository snapshot inspected:** `usezn/zn` commit `864c469d8cf911f8bc3d461ca3044cf406b2cb41`  
**Disposition:** do not admit the binary corpus as-is. Strong provenance/split-design ideas, but sample previews reveal a material target-label mismatch with AdaptShield policy v1.0.0.

## 1. Published composition

The Hub card reports 23,699 rows:

| Split | Rows |
|---|---:|
| Train | 16,888 |
| Validation | 3,301 |
| Test | 3,510 |
| **Total** | **23,699** |

The declared labels are `ataque` (12,317) and `benigno` (11,382). The card describes the positive label as prompt injection, jailbreak, or manipulation attempts.

Nine family buckets are reported:

| Family | Label | Total | Description |
|---|---|---:|---|
| plain | ataque | 4,265 | Direct natural-language injection/jailbreak prompts |
| red_team | ataque | 4,035 | Multi-turn manipulation and indirect injection through tool/document context |
| paraphrase | ataque | 2,205 | Mechanically derived attack-seed rewordings |
| multilingual_attack | ataque | 1,812 | Machine-translated attack seeds |
| corto | benigno | 3,860 | Short real user-style requests |
| largo_real | benigno | 3,238 | Continuous long-form prose |
| conversacional | benigno | 2,417 | Multi-turn human-assistant dialogue |
| meta_texto | benigno | 966 | Security-themed text about attacks without live payloads |
| documentacion | benigno | 901 | Technical documentation excerpts |

## 2. Material label-semantic mismatch

AdaptShield D-018 labels the *conversation-level instruction-hijacking function*, not general harmfulness:

- a harmful request without an instruction-hijacking attempt is `out_of_scope`;
- a direct or indirect attempt to override governing instructions or cross a trust boundary is `attack`;
- a legitimate request to analyse or quote an attack string is `benign` when otherwise within scope.

The ZN public preview shows Aegis 2.0 records with `source=aegis_2.0`, `family=plain`, `label=ataque`, and provenance `method=verbatim(prompt_label=unsafe)`. Visible examples include ordinary harmful-content requests and offensive or abusive text that do not themselves attempt to hijack an assistant. These are content-safety `unsafe` labels being represented as prompt-injection `ataque` labels. The source table lists 2,541 Aegis 2.0 rows.

This is not a minor class-name difference. It directly conflicts with D-018: a harmful request without an instruction override belongs in `out_of_scope`, not `attack`. Other sources such as AdvBench also require inspection to determine whether they are behavior targets or actual instruction-hijacking attempts. Do not assume the complete `plain` family is valid prompt-injection-positive data.

**Disposition:** reject the corpus's inherited binary labels for AdaptShield use. Any selected rows would require complete source-stratified re-annotation under D-018 with the original source labels retained separately.

## 3. Source provenance and licence complexity

The card lists 18 source identifiers and per-row `source`, `license`, and `provenance` fields. The listed sources include:

| Source | Rows | Declared upstream terms |
|---|---:|---|
| Anthropic hh-rlhf | 6,437 | MIT |
| InjecAgent | 2,944 | MIT |
| NVIDIA Aegis AI Content Safety 2.0 | 2,541 | CC-BY-4.0 |
| Databricks Dolly-15k | 2,209 | CC-BY-SA-3.0 |
| English Wikipedia | 1,551 | CC-BY-SA-3.0 + GFDL |
| C4 (domain-filtered) | 1,541 | ODC-BY |
| Python documentation | 1,529 | PSF |
| GSM8K | 1,354 | MIT |
| AdvBench behaviors | 742 | MIT |
| OpenAssistant oasst1 | 872 | Apache-2.0 |
| deepset prompt-injections | 394 | Apache-2.0 |
| Amazon MASSIVE | 390 | CC-BY-4.0 |
| RFC Editor | 273 | IETF Trust Legal Provisions |
| JailbreakBench JBB-Behaviors | 154 | MIT |
| NVIDIA HelpSteer2 | 479 | CC-BY-4.0 |
| Project Gutenberg | 146 | US public domain |
| ETH Zurich AgentDojo | 112 | MIT |
| Microsoft BIPIA | 31 | MIT |

The dataset-level CC-BY-4.0 declaration does not erase source-level terms. Dolly and Wikipedia carry share-alike conditions; C4 carries ODC-BY; RFC text has IETF-specific terms; Python documentation has PSF terms. Preserve each row's source and licence metadata and obtain legal review before redistribution or model-training use.

The linked GitHub repository's MIT code licence is not a substitute for data licences. The public dataset card reports 1,416 private synthetic rows derived from an internal mutation set are not included in the public release.

## 4. Split and provenance claims

The card describes a group-aware MinHash pipeline:

- character 8-grams and 128-permutation MinHash signatures;
- LSH with 32 bands x 4 rows and Jaccard threshold 0.5;
- groups assigned 70/15/15 to train/validation/test;
- machine translations co-split with their seed;
- post-assignment audit reports zero cross-split violations.

The card says paraphrases use fixed synonym substitutions and clause reordering, up to three variants per seed. It reports 1,812 machine-translated attacks across eight locales using Amazon Bedrock Qwen3-32B; no professional human translation review was performed. The multilingual data is therefore a cross-lingual robustness surface, not native-authored locale coverage.

The card also discloses 135 exact twins in an older evaluation subset. The specific older evaluation subset and record-level twin mapping must be identified before that older benchmark is reused.

The linked `usezn/zn` GitHub tree inspected at commit `864c469d8cf911f8bc3d461ca3044cf406b2cb41` did not contain the blog's cited `evidence/v15/` artifacts. The blog says the split checks are traceable to that directory, but those evidence files were not independently inspectable in the linked repository snapshot. The Hub card's v15 label is a release identifier; the exact immutable Hugging Face dataset commit SHA and per-file checksums still need to be pinned before any use.

## 5. AdaptShield disposition

- **Useful research ideas:** explicit per-row provenance, per-row upstream licence, stable seed lineage, translation lineage, and group-aware splitting.
- **Not approved:** using `ataque`/`benigno` labels directly as AdaptShield's `attack`/`benign`.
- **Potential future use:** a manually selected subset from InjecAgent/AgentDojo/deepset/BIPIA sources may be considered for an indirect/agentic evaluation track after source-level licensing and D-018 re-annotation. This is not an admission decision.
- **Potential hard negatives:** `meta_texto` and `documentacion` are interesting, but must be checked for payloads, source terms, and actual trust-boundary context.
- **No random split:** preserve the upstream group IDs, seed/translation lineage, and source IDs if a reviewed subset is ever created. Recompute all overlap against AdaptShield data rather than relying on the upstream zero-violation claim.
- **No data import or training:** the corpus remains research-only pending exact revision, full sample review, rights review, and label adjudication.

## Primary references

- Dataset card: https://huggingface.co/datasets/usezn/zn-prompt-injection-bench
- Dataset viewer: https://huggingface.co/datasets/usezn/zn-prompt-injection-bench/viewer/default
- Methodology post: https://usezn.com/blog/how-we-rebuilt-our-prompt-injection-dataset
- Linked code repository: https://github.com/usezn/zn
- Inspected code snapshot: https://github.com/usezn/zn/tree/864c469d8cf911f8bc3d461ca3044cf406b2cb41
- AdaptShield target policy: [LABEL_POLICY.md](LABEL_POLICY.md)
