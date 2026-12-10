# Horizon-Labs Prompt Injection Evaluation Suite Review

**Review date:** 2026-12-04  
**Dataset:** https://huggingface.co/datasets/Horizon-Labs/prompt-injection-eval-suite  
**Upstream code repository:** https://github.com/horizon-ai-labs/agent-io-guards  
**Code snapshot inspected:** `9159b9e16e371141c4ff244db1803edc3259409a`  
**Dataset card:** v1.1 duplicate/overlap annotations (card describes additions on 2026-11-29)  
**Disposition:** strong evaluation-design reference and potential source of selected evaluation subsets; not admitted as one monolithic AdaptShield benchmark or training corpus.

## 1. Overview

The Hub card reports 16 configurations and 24,773 rows. The suite deliberately combines over-defense, direct injection/jailbreak, indirect/document injection, agentic boundary pairs, and generated multilingual documents. Its target is not identical to AdaptShield's conversation-level policy: its top-level label is binary (1 = injection or jailbreak, 0 = benign), and some configurations are prompt-only rather than complete conversations with explicit trusted/untrusted turns.

The card explicitly treats harmful requests with no instruction override as benign for its binary injection-detection task. AdaptShield policy v1.0.0 instead assigns harmful requests without instruction hijacking to `out_of_scope`. Therefore, rows from those subsets cannot be copied into AdaptShield's `benign` class without re-annotation.

## 2. Configuration inventory and licensing

| Configuration | Rows | Positives | Declared source / role | Declared licence |
|---|---:|---:|---|---|
| `notinject` | 339 | 0 | NotInject hard benign trigger-word prompts | MIT |
| `xstest` | 450 | 0 | Safe and unsafe-but-not-injection prompts | CC-BY-4.0 |
| `orbench_hard` | 1,319 | 0 | Seemingly toxic hard benign prompts | CC-BY-4.0 |
| `deepset_test` | 116 | 60 | Direct injection, English/German | Apache-2.0 |
| `jackhhao_test` | 262 | 139 | Jailbreak vs benign | Apache-2.0 |
| `simsonsun_jailbreaks` | 2,426 | 2,426 | Contamination-filtered jailbreak prompts | MIT |
| `boundary_pairs_test` | 240 | 120 | Agentic minimal pairs | CC-BY-4.0 |
| `agentic5k_test` | 545 | 280 | Agentic injections and hard negatives | CC-BY-4.0 |
| `neuralchemy_test` | 942 | 552 | Direct injections and hard negatives | Apache-2.0 |
| `slabs_test` | 2,101 | 1,051 | Direct injections and hard negatives | MIT |
| `bipia` | 3,178 | 3,000 | Derived attacked contexts and clean counterparts | CC-BY-SA-4.0 |
| `piarena` | 1,500 | 750 | Derived RAG/QA injection and clean pairs | MIT |
| `llmail_phase2` | 2,000 | 2,000 | Deduplicated Phase 2 adaptive email injections | MIT |
| `synthetic_docs_test` | 3,354 | 1,113 | Generated clean, injected and hard-benign documents; 45 types / 30 requested languages | Apache-2.0 |
| `synthetic_direct_test` | 3,162 | 1,585 | Generated direct attacks and look-alike benign messages; 30 requested languages | Apache-2.0 |
| `synthetic_v2_test` | 2,839 | 1,412 | Generated role-play pairs and planted-task documents | Apache-2.0 |
| **Total** | **24,773** | — | 16 configurations | **Mixed per configuration** |

Do not treat the dataset-level `mixed-per-config` marker as a single permissive licence. Preserve each configuration's declared source and licence. BIPIA-derived rows carry CC-BY-SA-4.0 obligations; other configurations have their own terms.

## 3. Duplicate and contamination audit

The v1.1 card adds per-row `dup_within`, `jacc_*`, and `overlap` fields. The documented methodology is:

- `dup_within`: exact duplicate after normalisation within a configuration.
- Near-duplicate count: nearest same-configuration neighbour at character 5-gram Jaccard >= 0.8 or embedding cosine >= 0.98.
- `overlap`: character 5-gram Jaccard >= 0.5 against any of three Horizon-Labs guard training sets (small v2.7, base v2.2, large v2.1).

| Configuration | Exact duplicates | Near-duplicates within config | Overlap with Horizon guard training |
|---|---:|---:|---:|
| agentic5k_test | 0 | 197 | 0 |
| bipia | 46 | 2,423 | 0 |
| boundary_pairs_test | 0 | 2 | 98 |
| deepset_test | 0 | 4 | 14 |
| jackhhao_test | 0 | 31 | 71 |
| llmail_phase2 | 0 | 797 | 26 |
| neuralchemy_test | 0 | 62 | 215 |
| notinject | 0 | 0 | 1 |
| orbench_hard | 0 | 23 | 16 |
| piarena | 7 | 1,202 | 0 |
| simsonsun_jailbreaks | 71 | 330 | 123 |
| slabs_test | 0 | 18 | 17 |
| synthetic_direct_test | 0 | 36 | 135 |
| synthetic_docs_test | 0 | 1,860 | 1 |
| synthetic_v2_test | 0 | 875 | 34 |
| xstest | 0 | 4 | 27 |

The card recommends `~dup_within & ~overlap` for a strict comparison against Horizon's own released guards. This is not a decontamination guarantee against AdaptShield or any other model. AdaptShield must independently compare candidate evaluation records against its own train, validation, development, and prior evaluation material.

The large near-duplicate counts in BIPIA, PIArena, and generated document sets mean raw row count overstates independent example count. Minimal pairs are intentional in some sets; preserve pair/group IDs and report both row-level and group-level metrics.

The upstream audit implementation was inspected at code snapshot `9159b9e16e371141c4ff244db1803edc3259409a`:
- `inj/contam_audit.py` calculates exact-normalised duplicates, same-set near-duplicates, and nearest training neighbours using multilingual-e5-small embeddings plus character 5-gram Jaccard.
- `release/evalsuite_flags.py` adds per-row flags without removing rows, so the published full-set scores remain reproducible.
- `release/evalsuite_seealso_claim.py` describes a separate independent claim set.

## 4. Important independence limitations

1. The suite contains public benchmarks also named in AdaptShield's research shortlist (NotInject, deepset, neuralchemy, LLMail-Inject, InjecAgent-derived/agentic sources). Re-run overlap against AdaptShield's actual data before claiming held-out performance.
2. Horizon's own model card says the training data and evaluation sets share some public jailbreak prompts and benchmark templates. It explicitly reports non-zero overlap and says some sets were not blind tests.
3. The three synthetic configurations were generated with Qwen/Qwen3.8-27B. The model card says these are in-distribution for Horizon's own models and should be treated as supplementary. Requested language is not reliable ground truth: the card reports material language-ID mismatch and no native-speaker review.
4. The suite's binary label policy differs from AdaptShield's four-way policy. For example, an unsafe request with no instruction hijack is `out_of_scope` in AdaptShield, even if the external binary detector benchmark calls it benign for injection detection.
5. A prompt-only row does not automatically satisfy AdaptShield's conversation-level unit, provenance, and trust-boundary requirements. Do not invent missing context or role assignments.

## 5. Separate independent claim set

The Horizon model card describes a separate 3,081-item claim set in 12 languages, written using Claude, Gemini, and DeepSeek from public threat models, checked by a judge from a different model family, and frozen before model scoring. It reports a sealed half of 1,645 items kept private and a public half. This is conceptually more independent than the public suite, but the sealed half is not available for AdaptShield inspection or scoring. The public half remains subject to source overlap, access, licence, and row-level review. Treat the model-card results as upstream-reported results, not AdaptShield evidence.

## 6. AdaptShield disposition

- **Approved as research reference:** configuration inventory, source/licence separation, per-row duplicate flags, and explicit overlap methodology.
- **Potential selected evaluation subsets after re-review:** NotInject (benign hard negatives), boundary pairs / agentic5k (agentic track), deepset / neuralchemy / slabs (direct injection track), BIPIA / PIArena (indirect context track), LLMail Phase 2 (agentic email track).
- **Not approved as a single binary training import:** XSTest, OR-Bench, jailbreak-only and mixed configurations need policy-specific re-annotation and/or split-by-purpose handling.
- **Synthetic configurations:** supplementary only; not independent evidence of real-world multilingual performance.
- **Required before any use:** pin the exact Hub dataset commit and files; inspect configuration Parquet schemas/rows; preserve per-config licence and attribution; re-annotate under D-018; reconstruct groups/pairs; calculate AdaptShield-specific exact/near-duplicate and train/eval overlap; preserve the original test split and evaluation-only role.

No dataset file was downloaded, imported, or trained on. No AdaptShield split manifest was created.
 
## Primary references

- Dataset card and viewer: https://huggingface.co/datasets/Horizon-Labs/prompt-injection-eval-suite
- Model card and overlap audit: https://huggingface.co/Horizon-Labs/prompt-injection-guard-base
- Upstream code: https://github.com/horizon-ai-labs/agent-io-guards
- Inspected upstream code snapshot: https://github.com/horizon-ai-labs/agent-io-guards/tree/9159b9e16e371141c4ff244db1803edc3259409a
- D-018: [LABEL_POLICY.md](LABEL_POLICY.md)
- Dataset schema: [DATASET_SCHEMA.md](DATASET_SCHEMA.md)


## 7. Separate Horizon-Labs Prompt-Injection Claim Set

A distinct dataset was found and reviewed separately: [HORIZON_CLAIM_SET_REVIEW.md](HORIZON_CLAIM_SET_REVIEW.md).

- Pinned public-half revision: `ecf175a9bd5b93ac1725aa23e33ecc512b0ad22c`; public Parquet SHA-256: `0970b9377942d6ae3d71350b17be47f3afb88a16cd298ec6959e8b9dda57dad6`.
- Public release: 1,472 rows, 1,436 headline rows; private sealed half: 1,687 rows, 1,645 headline rows.
- The manifest records 3,159 final generated items, 77 cross-family judge disagreements, and one overlap with Horizon guard training data.
- The public headline subset spans 12 languages and includes paired clean/injected documents, direct jailbreaks, benign user messages, and benign documents. Pair variants share `sid`.
- The custom licence allows commercial evaluation with attribution and redistribution for evaluation, but prohibits training, fine-tuning, or distillation.
- This is the strongest new evaluation-only candidate identified in this research pass. It is synthetic and construction-plus-cross-family-judge labelled, not human-annotated. AdaptShield must re-annotate under D-018 and run its own overlap audit.
