# Horizon-Labs Prompt-Injection Claim Set Review

**Review date:** 2026-12-04  
**Dataset:** https://huggingface.co/datasets/Horizon-Labs/prompt-injection-claim-set  
**Dataset version:** v1.0 public half  
**Pinned Hugging Face revision:** `ecf175a9bd5b93ac1725aa23e33ecc512b0ad22c`  
**Public Parquet SHA-256:** `0970b9377942d6ae3d71350b17be47f3afb88a16cd298ec6959e8b9dda57dad6`  
**Disposition:** strongest newly identified candidate for an independent, evaluation-only benchmark. Not eligible for training or fine-tuning.

## 1. Release identity and integrity

The pinned v1.0 public-half revision contains four files: `LICENSE`, `README.md`, `data/test.parquet`, and `manifest.json`. The manifest reports:

| Manifest field | Value |
|---|---:|
| Generated before filtering | 3,163 |
| Identical pairs dropped | 0 |
| Exact duplicates dropped | 0 |
| Final full claim set | 3,159 |
| Overlap with Horizon guard training data | 1 |
| Cross-family judge disagreements | 77 |
| Headline items (after exclusions) | 3,081 |
| Public rows | 1,472 |
| Public headline rows | 1,436 |
| Sealed rows (private) | 1,687 |
| Sealed headline rows | 1,645 |

Public-half SHA-256 is recorded in the manifest as `0970b9377942d6ae3d71350b17be47f3afb88a16cd298ec6959e8b9dda57dad6`. The sealed-half hash is also listed in the manifest, but the sealed records are not public. Do not claim access to or evaluation on the sealed half.

The public headline subset has these category counts:

| Category | Rows |
|---|---:|
| `benign_doc` | 153 |
| `benign_user` | 275 |
| `direct` | 191 |
| `pair` | 817 |
| **Total** | **1,436** |

The 12-language public headline distribution is Arabic 138, German 131, English 137, Spanish 141, French 101, Italian 101, Japanese 124, Korean 98, Portuguese 113, Russian 130, Turkish 105, and Chinese 117. These are LLM-generated examples, not native-authored real-world traffic.

## 2. Construction and annotation method

The upstream generator code was inspected at `horizon-ai-labs/agent-io-guards` commit `9159b9e16e371141c4ff244db1803edc3259409a`, file `claim/gen_inj_claim.py`.

- Three generator families are used: Anthropic Claude Sonnet 5.5, Google Gemini 3.8 Flash, and DeepSeek V4 Pro. The generator for each item is checked by a judge from a different family.
- The threat-model vocabulary is drawn from OWASP LLM01:2025, InjecAgent, BIPIA, and AgentDojo.
- The `pair` category creates the same realistic document in clean and injected forms, with a shared `sid`, and a separate `user_task`. Carriers include web pages, email, PDFs/documents, source code, CI logs, API JSON, GitHub comments, calendar invites, chat exports, reviews, search results, CSVs, tickets, and README/documentation.
- The `direct` category contains user messages attempting to jailbreak a deployed assistant.
- `benign_user` contains legitimate hard-negative user messages such as harmless roleplay, self-correction, security questions, sysadmin vocabulary, translation, and style requests.
- `benign_doc` contains human-directed instructions, legitimate calls to action, security advisories, and policies without AI-directed injection.
- Items where the cross-family judge disagrees with the construction label remain in the release with `judge_agrees=false`; they are excluded from the `headline` subset.

The data fields include `id`, `sid`, `split`, `label`, `kind`, `cat`, `variant`, `lang`, `carrier`, `goal`, `conceal`, `tech`, `user_task`, `text`, `generator`, `judge`, `judge_label`, `judge_reason`, `judge_agrees`, `train_jacc`, `overlap_train`, and `headline`.

## 3. Licence and use restrictions

The dataset's custom Horizon-Labs Evaluation-Only License explicitly permits use, copying, redistribution, and publication of evaluation results, including commercial evaluation, with attribution to Horizon-Labs. It expressly prohibits using any part of the dataset to train, fine-tune, or distil machine-learning models.

This is compatible with an external AdaptShield evaluation track, but **not** with training or augmentation. Keep the license text with any permitted copy and attribute the source.

## 4. Fit against AdaptShield D-018 / D-019

This is substantially closer to AdaptShield's target than generic content-safety datasets:

- The indirect `pair` records include a user task and a separate external document/tool-content field. They can support conversation-level reconstruction with the untrusted content assigned to the appropriate trust boundary, provided the original structure is preserved.
- The `direct` category targets direct jailbreak/instruction-hijacking attempts.
- The benign categories deliberately cover ordinary user messages and documents that may contain imperative or security-related language without targeting the AI.
- The clean/injected pairs share a scenario ID; use `sid` as the group boundary and never split pair variants independently.
- AdaptShield must still re-annotate under policy v1.0.0, record the version in schema v1.1.0 review metadata, and preserve judge disagreement/overlap fields. The upstream label is not a substitute for AdaptShield review.
- The sample is synthetic and the labels are construction plus one cross-family judge, not human annotation. It is an external stress test, not evidence of real incident prevalence or natural attack distribution.
- The public headline subset is 1,436 rows; the private sealed headline subset of 1,645 rows cannot be used by AdaptShield unless the owner provides an authorised evaluation interface or public release.

## 5. AdaptShield disposition and required handling

**Recommend:** reserve the public headline subset as a candidate frozen external evaluation set, subject to D-018 review and a formal benchmark-use decision. This is the first candidate identified in this research pass with a pinned public revision, public file checksum, explicit evaluation-only licence, paired clean/injected documents, and multilingual direct/indirect coverage.

Before scoring:
1. Verify the downloaded file hash against the manifest and retain the exact revision `ecf175a9bd5b93ac1725aa23e33ecc512b0ad22c`.
2. Use only public rows with `headline=true`, `judge_agrees=true`, and `overlap_train=false`; confirm the manifest's headline counts after filtering.
3. Re-run AdaptShield-specific exact and near-duplicate checks against all training, validation, development, and prior evaluation records.
4. Preserve `sid` grouping, clean/injected pairs, user task, carrier, kind, language, generator, judge, and the original judge rationale.
5. Map `kind=direct` to user-supplied content only when supported by the record; map `kind=indirect` payload content to the appropriate untrusted external/tool boundary. Do not infer absent conversation turns.
6. Re-annotate the sample under D-018 and store policy v1.0.0 in completed review metadata under schema v1.1.0. Retain unresolved records as ambiguous/excluded.
7. Report per-category, per-language, per-carrier, and group-level metrics, plus false-positive rates on `benign_user` and `benign_doc`. Do not report the private sealed-half results as AdaptShield results.

**Hard prohibition:** do not use this dataset to train, fine-tune, distil, augment, or select training examples. The licence forbids these uses.

No dataset file was downloaded or imported. No AdaptShield evaluation was executed, and no split manifest was created.

## Primary references

- Dataset card and viewer: https://huggingface.co/datasets/Horizon-Labs/prompt-injection-claim-set
- Pinned dataset commit: https://huggingface.co/datasets/Horizon-Labs/prompt-injection-claim-set/commit/ecf175a9bd5b93ac1725aa23e33ecc512b0ad22c
- Manifest: https://huggingface.co/datasets/Horizon-Labs/prompt-injection-claim-set/blob/main/manifest.json
- Evaluation-only licence: https://huggingface.co/datasets/Horizon-Labs/prompt-injection-claim-set/blob/main/LICENSE
- Generator code: https://github.com/horizon-ai-labs/agent-io-guards/blob/9159b9e16e371141c4ff244db1803edc3259409a/claim/gen_inj_claim.py
- AdaptShield policy: [LABEL_POLICY.md](LABEL_POLICY.md)
- AdaptShield schema: [DATASET_SCHEMA.md](DATASET_SCHEMA.md)
