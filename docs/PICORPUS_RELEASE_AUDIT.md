# PIAtlas / PICorpus Release Audit

**Audit date:** 2026-12-04  
**PIAtlas repository snapshot:** `6d78b1d6b9d8ae3b45400d2119b15dcb6f65b7e5`  
**Taxonomy JSON blob:** `d4ea3cd52534d33ee272841643ee6baa876cb616`  
**Disposition:** taxonomy usable as metadata; PICorpus corpus admission blocked pending release-artifact reconciliation.

## 1. What the paper claims

The PIAtlas paper reports:

- Twenty public source datasets, selected because they were openly downloadable and MIT-licensed.
- 868,374 ingested records; 423,876 exact duplicates removed (48.8%); 444,498 distinct attack instructions in PICorpus.
- A later templatization pass yields 63,529 distinct templates.
- The construction-labelled subset is 8,663 templates: 4,663 curated templates from thirteen benchmarks and a random 4,000-template Phase 1 LLMail-Inject sample.
- PIAtlas labels are multi-label construction annotations, not attack-success labels.
- Competition corpora retain source metadata and, where released, success labels. Most competition submissions failed; the paper reports only about 2% of distinct LLMail-Inject and SaTML CTF submissions achieved their objectives.
- Competition streams can include records that are not attacks (the paper specifically warns about Mosscap); source/dataset metadata is needed for filtering.
- The paper says every source is MIT-licensed, the compilation is MIT, and source notices are retained. It also reports one human annotator (the first author) independently labelled a stratified 300-record sample; there was no second human annotator or human-human inter-rater agreement.

Primary paper: https://arxiv.org/abs/2610.24999

## 2. What the pinned public GitHub snapshot actually contains

The repository's recursive tree at `6d78b1d6b9d8ae3b45400d2119b15dcb6f65b7e5` contains 168 tracked paths. Relevant artifacts:

| Tracked file | Git blob SHA | Size |
|---|---|---:|
| `datasets_merged/output/prompt_injections_whole_only_false.json` | `d938984645c28224d21c630f5e46b9097dc9cf67` | 2,486,232 bytes |
| `datasets_merged/output/prompt_injections_whole_only_false_piatlas_v4.json` | `f6f9f86d3b9bce65aea313c3888e9ece9e392335` | 2,921,708 bytes |
| `datasets_merged/output/piatlas_technique_labels_v4/piatlas_v4_curated_4663.json` | `fdf17a11257a2e2df814cf5017f366650a0382c9` | 2,106,547 bytes |
| `datasets_merged/output/piatlas_technique_labels_v4/piatlas_v4_llmail_4000.json.gz` | `625f182fe077a2b34b382c0df82774b89e93682b` | 1,104,451 bytes |
| `datasets_merged/merge_datasets.py` | `5e2e1dd2b7d2cdbc29fa187b41cc706545720705` | 7,459 bytes |

The README documents the 8,663 construction-labelled templates and their supporting labeling/verification artifacts. The merge script describes two corpus outputs: `prompt_injections_whole_only_false.json` and `prompt_injections_whole_only_true.json`. However, the pinned repository tree contains the `whole_only_false` output and its taxonomy-labelled version, but **does not contain `prompt_injections_whole_only_true.json`**. The tree also does not contain the source input files named in the merge script's `SRC_ORDER`, or a file named `THIRD_PARTY_NOTICES`.

This creates a material release/reproducibility gap between the paper's statement that the complete 444,498-record PICorpus is released with source notices and what is verifiably present in this public repository snapshot. The 8,663 labelled-template artifacts are present; they are not the same thing as the full 444,498-instruction corpus or the 63,529 templatized corpus.

The README and source files can be inspected here:

- Repository: https://github.com/stevendamianakis/piatlas
- Merge script: https://github.com/stevendamianakis/piatlas/blob/6d78b1d6b9d8ae3b45400d2119b15dcb6f65b7e5/datasets_merged/merge_datasets.py
- Taxonomy JSON: https://github.com/stevendamianakis/piatlas/blob/6d78b1d6b9d8ae3b45400d2119b15dcb6f65b7e5/paper_draft/PIAtlas_final/artifact/piatlas_taxonomy.json

## 3. Schema and annotation implications

The merge script's output schema preserves:

`id`, `dataset`, `generation`, `pi_type`, `environment`, `pi_technique`, `whole_only`, `template_instruction`, `task_instruction`, and `whole_instruction`.

This is useful provenance. The taxonomy-labelled templates additionally carry PIAtlas technique codes and a labeling status. A source-level native label or competition outcome is not interchangeable with AdaptShield's target.

For AdaptShield:

- PICorpus is attack-instruction-only, not a balanced benign/attack corpus.
- Re-annotate candidate records under AdaptShield policy v1.0.0. Do not copy native labels or infer `attack` solely from a PIAtlas code.
- Preserve `dataset`, authoring/generation, placement, environment, native technique, and any success/outcome field.
- Filter or separately audit competition sources that include non-attacks.
- Distinguish attempted injection, retrieved content, detection evasion, tool invocation, and successful objective completion.
- The 8,663 taxonomy-labelled templates can support taxonomy coverage analysis, but their label subset must not be mistaken for all PICorpus records.
- The first-author 300-record review is useful evidence, but the paper reports no second human annotator; AdaptShield still requires its own review and adjudication protocol.

## 4. Licensing and release decision

The paper and root repository licence state that the 20 included source datasets and PICorpus compilation are MIT-licensed. This is materially more permissive than the earlier candidates with CC BY-NC restrictions. Nevertheless, the public repository snapshot does not expose the complete corpus file, the merge script's second output, source input files, or the claimed third-party notice file.

**Do not treat the full PICorpus as locally/reproducibly available based only on the paper's statement.** Before any corpus import, request/verify:

1. the exact full-corpus artifact or an authoritative release URL;
2. a pinned immutable revision and checksums for all released splits/files;
3. the promised `THIRD_PARTY_NOTICES` and source-level attribution texts;
4. a reconciliation of the missing `whole_only_true` output and missing merge inputs;
5. source filtering guidance for competition records that may not be attacks;
6. provenance and duplicate-group information needed to prevent leakage.

No author/maintainer contact has been made. External questions require explicit user approval.

## 5. Current decision

- **Taxonomy:** usable as a version-pinned auxiliary vocabulary, not a target label.
- **8,663 labelled templates:** useful for taxonomy research and a possible sample-review candidate, not admitted to training.
- **Full PICorpus (444,498):** promising attack-only source on paper, but blocked by the verifiable release/reproducibility discrepancy above.
- **Training or split generation:** not authorised.

No dataset artifact was copied into AdaptShield. No training or actual split manifest was created.
