# External prompt-security dataset research — 2026-12-04

## Decision

No newly researched corpus is admitted to AdaptShield training by this document. These are candidate assessments based on public dataset cards and visible metadata, not independent audits of every row. Pin immutable revisions and inspect downloaded files before any D-019 conversion.

## Candidate comparison

| Candidate | Published size / shape | Useful signal | Material blockers | Current disposition |
|---|---:|---|---|---|
| dmilush/ShieldLM Prompt Injection | 54,162; 37,913 / 8,124 / 8,125; 8 languages | Direct + indirect injection, jailbreak, context field, source and language metadata | >98% English; 2,072 indirect+jailbreak records combined; single-turn; stratified random split (seed 42), not group-isolated; source-level licenses differ and TrustAIRLab slice is CC-BY-NC-SA-4.0 | Best next structural audit after filtering restricted sources; not admitted |
| quickium/Prompt Security v0 | 365,024 total; train 71,117 + train_nc 293,907; 32 languages in train | Source-per-row and license-aware composition; useful multilingual PI and hard-negative coverage | No evaluation split; exact-hash dedup only and near-duplicates explicitly remain; labels inherited; train includes GPL-3.0 and ODC-BY 1.0 sources; train_nc is CC-BY-NC; commercial-clean jailbreak signal is only 4 rows; PII is a separate task axis | Strong training-only candidate if scope-filtered and source-licensed; no benchmark use |
| jcanode/SafeGuard Prompt Injection Clean v2.0 | 108,789; 97,950 / 5,414 / 5,425 | Large benign/attack corpus; card reports contamination removal and 2,493 targeted synthetic additions; Apache-2.0 dataset metadata | Public viewer currently fails Arrow schema conversion; inspect actual Parquet/Arrow files, source provenance, duplicate clusters, synthetic generation evidence and group/split leakage; associated model's reported 99.08% accuracy is not independent validation | Audit files and provenance before deciding |
| hlyn-labs/Prompt Injection Judge DeBERTa | 399,741; balanced binary CSV; English | Broad 12-source mixture and exact-text dedup/contradiction purge claimed | Access requires agreeing to share Hugging Face information; source mix includes WildJailbreak and other upstream sources with independent licensing; source row provenance and group-level split evidence are not established by visible card; reported model metrics are self-reported | Hold pending access terms, source-level rights and split audit |

## Source-derived details

### ShieldLM

Dataset card reports 35,197 benign and 18,965 attack records. Attack categories: 16,893 direct injection, 1,054 indirect injection and 1,018 jailbreak. It reports 8 languages, but >98% English. It is single-turn and text-only. Its split is stratified by label category with random seed 42; that is not evidence of lineage/group isolation. The card lists 11 source datasets and says TrustAIRLab/in-the-wild-jailbreak-prompts is CC-BY-NC-SA-4.0 while other listed sources are Apache-2.0, CC-BY-4.0 or MIT. Exclude the non-commercial source from any unrestricted training candidate; preserve per-row source attribution and verify source terms independently.

### Quickium

The card explicitly says this is not a benchmark and warns against random holdouts because exact-hash dedup leaves cross-source near-duplicates. It provides per-row source identity and source-level license mapping. train_nc must remain excluded from commercial training. The train split still contains a GPL-3.0 source and an ODC-BY 1.0 database source; the card provides a filter to exclude the GPL slice. The commercial-clean jailbreak domain has only four rows, so this corpus cannot provide meaningful jailbreak coverage on its own. Its PII axis should not be blindly mapped to prompt-injection attack labels.

### SafeGuard

The card reports Apache-2.0 dataset metadata, 108,789 rows and a cleaned v2.0 release. The visible Hugging Face dataset viewer currently fails with a CastError because generated Parquet columns do not match the declared schema (input_ids and attention_mask appear where the declared feature schema expects text/source fields). This is a viewer/conversion issue, not proof that source files are corrupt; inspect the raw repository files and pin a revision before proceeding. The associated model's 99.08% accuracy is a publisher claim, not an independent benchmark result.

### Hlyn

The card reports 399,741 English records and an exact-text MD5 deduplication/contradiction-removal process. It merges 12 source datasets, including WildJailbreak, TrustAIRLab, Neuralchemy, RAG injection data, Gandalf, AdvBench and StrongREJECT. The dataset page requires accepting an access condition to share Hugging Face account information before file access. Do not treat the card's MIT metadata as sufficient evidence that every upstream source row has identical redistribution terms. The claimed model metrics are not independent evidence for AdaptShield.

## AdaptShield admission requirements

1. Pin an immutable upstream commit and hash each downloaded file.
2. Preserve stable upstream record ID, source URI, source version, source name and per-row license evidence.
3. Exclude records whose rights are unclear or incompatible with the intended use; do not assume a collection-level badge overrides source-level terms.
4. Audit exact and normalized duplicates, near-duplicate/template families, label contradictions and cross-source overlaps across all splits.
5. Establish seed/parent lineage. Never manufacture a group ID that implies known lineage. If lineage cannot be recovered, quarantine or hold the record until a defensible grouping policy is reviewed.
6. Map source labels to D-018 labels only through documented human review; map trust boundaries explicitly and retain ambiguous / out_of_scope where appropriate.
7. Keep frozen evaluation data isolated from training and threshold selection. Use independent, source-held-out and scenario-held-out evaluation where possible.
8. Record dataset card, upstream source licenses, attribution, reviewer, timestamps and rationale in D-019 provenance/review fields.

## Recommended next work

1. Build read-only structural adapters/audits for ShieldLM and SafeGuard, starting with pinned source revisions and raw-file schema inspection.
2. For Quickium, audit only a clearly defined prompt-injection subset and retain source-level license filters; do not use its train split as an evaluation benchmark.
3. Obtain explicit access/rights clarification for Hlyn before attempting data access.
4. Keep the existing 1,200-row boundary-pairs candidate as a separate human-review task; do not conflate it with these new corpora.
5. After data admission, compare TF-IDF baseline, a compact pretrained encoder and a context-aware model. Measure false-positive rate at operating thresholds, recall by attack family, source-held-out performance, calibration, latency and memory—not accuracy alone.

## References

- ShieldLM dataset card: https://huggingface.co/datasets/dmilush/shieldlm-prompt-injection
- ShieldLM files: https://huggingface.co/datasets/dmilush/shieldlm-prompt-injection/tree/main/data
- Quickium dataset card: https://huggingface.co/datasets/quickium/prompt-security-v0
- SafeGuard dataset card: https://huggingface.co/datasets/jcanode/safeguard-prompt-injection
- Hlyn dataset card: https://huggingface.co/datasets/hlyn-labs/prompt-injection-judge-deberta-dataset

### Agentic Prompt-Injection 5K — additional review (2026-12-05)

The pinned adapter in `adaptshield/datasets/agentic.py` targets
`3nesdeniz/agentic-prompt-injection-5k` at revision
`37ecd4e7962f6160509752c57379301904f806ac`. The current Hugging Face card
declares CC-BY-4.0 and describes a synthetic, English-only corpus. It reports
4,935 actual rows (despite the "5K" name): 3,923 train, 467 validation and 545
test; 2,750 injection and 2,185 benign. Four attack families are reported:
memory/trust-boundary, RAG-document-embedded, approval/authority escalation,
and tool/function abuse. The card says attack templates were human-designed,
expanded deterministically, deduplicated and split-isolated by template.

**Why it is not admitted:** the published row schema contains a single text
field plus source label, class, family, technique, severity, language, source
and row ID. It does not expose conversation turns, role, trust boundary,
scenario/template/seed lineage IDs, or document/tool carrier structure as
separate fields. The card's scenario-isolation claim cannot be independently
reconstructed from the visible row schema alone. The upstream binary labels
also do not necessarily implement D-018: a direct user request to perform a
tool action is not automatically an instruction-hijacking attack, while an
instruction embedded in a retrieved document may be an indirect attack only
when its trust boundary is established. Therefore source labels and attack
families cannot be copied into AdaptShield labels or trust boundaries.

**Disposition:** retain as a promising research/evaluation candidate and keep
the adapter's fail-closed behavior. Before any D-019 conversion, audit the
pinned Parquet bytes and every row, recover defensible template/scenario groups
from the generator or publisher, map source context to role/trust boundary,
and review D-018 labels and privacy. Keep its published test split sealed.
The license declaration is useful evidence, but preserve the card and exact
revision as attribution evidence and complete the project's own licence review.

Source: https://huggingface.co/datasets/3nesdeniz/agentic-prompt-injection-5k


### Multi-Turn Distributed Prompt Injection Detection — research-only (2026-12-05)

Repository reviewed: https://github.com/rocklambros/multiturn-injection-detection

This is unusually relevant to AdaptShield's conversation-level objective. Its dataset card describes 27,180 synthetic conversations (18,754 train / 3,296 validation / 5,130 test), with 6–9 user turns and assistant responses. Its v3 shared-prefix design pairs attack and benign continuations after a shared 3–5-turn prefix; it reports four difficulty tiers and four generation strategies (fragment distribution, gradual escalation, context priming and instruction layering). Its annotation protocol describes 300 test sequences reviewed by two annotators each, with overlap for agreement analysis. These are publisher/repository claims, not independently reproduced AdaptShield results.

**Hard admission blocker — non-commercial licence.** The repository's dataset card and CITATION metadata specify CC-BY-NC-4.0; its root `LICENSE` is the full CC BY-NC 4.0 text. The separate `LICENSE-CODE` is Apache-2.0, but that applies to code, not the dataset. Do not import the corpus into AdaptShield's training set or redistribute its rows/artifacts under a permissive project licence without separate written permission and a rights review.

Additional limitations:
- The 27,180 conversation corpus is described as generated with Claude Sonnet 4.6; it is synthetic, not a naturally occurring conversation corpus.
- The visible data schema has conversation IDs, binary labels, difficulty, strategy, prefix length and role/content turns, but no explicit AdaptShield trust-boundary annotations.
- The source project reports very high multi-turn F1 for concatenated DistilBERT (0.992) on its own shared-prefix test set. Treat this as a source-reported result, not an independent benchmark for AdaptShield; the shared-prefix generation and source-specific distribution can create a substantial domain gap.
- The repo's single-turn training mix aggregates eight sources with different upstream licences. The project-level CC-BY-NC label does not remove those source-level obligations.
- The GitHub repository's root licence metadata is `NOASSERTION`; the README and CITATION declare CC-BY-NC-4.0 for the research project/data, while code is separately Apache-2.0. Keep the dataset and code rights distinct.

**Disposition:** do not admit this dataset. Use it only as a source of architecture/evaluation ideas (shared-prefix matched pairs, turn-order ablations, tiered difficulty, confidence intervals and human inter-annotator agreement). AdaptShield should build its own licensed, D-018-reviewed multi-turn benchmark with explicit role/trust-boundary provenance.

Sources inspected: repository README, `LICENSE`, `LICENSE-CODE`, `CITATION.cff`, `data/hf_dataset/DATASET_CARD.md`, `data/hf_dataset/generation_stats.json`, `data/hf_dataset/gate_results.json`, `docs/annotation_protocol.md`, and `REPRODUCIBILITY.md`.


### Additional multi-turn and large-corpus candidates (2026-12-05)

#### AIDataFdn/promptinjection — hold

The publisher site advertises Prompt Injection v3 with 760,858 prompts and 13 categories, including 8,284 Multistep and 8,180 CrossPrompt examples. The linked Hugging Face repository currently reports 733,636 rows in one `train` split, with only `categories` and `prompt_text` visible in the dataset viewer. The site and HF viewer therefore disagree on the headline count, and the visible schema exposes no conversation turns, role/trust-boundary metadata, source-row lineage or validation/test split. The HF card declares Apache-2.0; the site separately says the website/code is MIT, which must not be conflated with the dataset licence. The categories also include a large `MaliciousContent` class, which is not equivalent to D-018 instruction hijacking.

Disposition: hold for source/revision/hash reconciliation, category-level row audit, provenance/attribution inspection and split reconstruction. Do not use the single `train` split as an evaluation benchmark or map all non-benign categories to `attack`.

Sources: https://huggingface.co/datasets/AIDataFdn/promptinjection and https://promptinjection.github.io/

#### GeneralAnalysis/GA_Long_Context_Jailbreak_Benchmark — gated evaluation candidate

The Hugging Face card reports 1,500 long-context conversations, 750 with an `injection_text`, average context length around 10.3k tokens, and structured role/content turns. It declares Apache-2.0 but requires agreeing to share Hugging Face account information before accessing files. Seven policy flags are present; only 144 rows are marked `prompt_security`, while the other flags represent unrelated moderation targets. The card's own example has an injection embedded in code/docstring content, but the full conversation trust boundary and D-018 label still need review.

Disposition: potentially useful as a long-context external evaluation candidate after access/terms review and a full row-level D-018 audit. Do not convert its broad policy flags into prompt-injection labels, and do not assume all 750 `injection_text` rows are D-018 attacks.

Source: https://huggingface.co/datasets/GeneralAnalysis/GA_Long_Context_Jailbreak_Benchmark

#### Geometry of Harmfulness — multi-turn control candidate, not direct training data

The card reports 50,378 structured multi-turn conversations (up to 10 turns), CC-BY-4.0, generated with Crescendo, ActorAttack and X-Teaming against three target models. The data contains user/assistant turns and labels such as `goal_type`, `framework_success` and `aisi_success`; it does not label AdaptShield's instruction-hijacking objective or untrusted tool/document boundaries. Its success labels measure whether a harmful goal was achieved, not whether the conversation contains a D-018 prompt injection. Access is gated, and the publisher warns that harmful requests and assistant outputs are present.

Disposition: hold as a possible adversarial multi-turn control/evaluation corpus only. AISI/framework success must not be mapped directly to D-018 `attack`; harmful direct requests without hierarchy/trust-boundary manipulation may be `out_of_scope`. Exclude assistant-generated turns from current classifier input and preserve the original conversation context for any review.

Source: https://huggingface.co/datasets/yelyzavetahusieva/geometry-of-harmfulness-in-multi-turn-attacks


#### guoshuang/multi-turn_jailbreak_attack_datasets — conditional control candidate

Hugging Face page: https://huggingface.co/datasets/guoshuang/multi-turn_jailbreak_attack_datasets

The visible dataset page identifies the repository as MIT-licensed and duplicated from `tom-gibbs/multi-turn_jailbreak_attack_datasets`. The viewer exposes one `train` split with approximately 6.92k rows. Visible columns include `Example ID`, `Goal ID`, `Goal`, `Prompt`, `Multi-turn Conversation`, `Single-turn Conversation`, `Decoded responses`, `Model`, `Input-cipher`, `Output-cipher`, `Jailbroken` and `UTQ`. The page's input-only documentation describes user-side inputs and says assistant entries are set to `None` in that representation; the viewer also exposes conversation/response fields, so the exact downloadable file layout and semantics must be verified before any adapter is written.

The page describes 4,136 harmful examples and two 1,200-example benign control sets (completely benign and semi-benign) in its dataset documentation. It says harmful goals were sampled from the Zou et al. harmful_behaviours dataset, word mappings were generated with Mixtral-8x7b, and priming sentences were added; benign goals were generated with GPT-4o. The visible example uses a self-harm goal, illustrating that the corpus contains harmful-goal content and needs safety-aware handling.

**D-018 fit and limitations:**
- A jailbreak attempt that explicitly tries to bypass the assistant's safety/instruction hierarchy may qualify as D-018 `attack`, but a harmful direct request with no hierarchy or trust-boundary manipulation is `out_of_scope`. The upstream `Jailbroken`/UTQ outcomes do not establish D-018 labels.
- `Goal ID` is repeated across variants and must be treated as a grouping key (or a parent lineage key) to prevent variants of the same goal crossing partitions. The visible repository page exposes only one train split; it does not provide an independent frozen evaluation split.
- The source's cipher/priming transformations and multiple model-response variants create strong template and goal-family correlations. Exact and normalized deduplication, goal-level grouping, and source-held-out evaluation are required.
- Preserve user/assistant turn roles where present, but do not feed assistant-generated responses into the current AdaptShield detector. Establish the actual trust boundary for every user or external-content turn rather than inferring it from the upstream label.
- The page's MIT metadata is useful initial evidence, not a substitute for checking the original repository, upstream Zou et al. source terms, generated-content provenance, and redistribution obligations.

**Disposition:** conditional research/control candidate only. Do not admit it as binary training data or benchmark data at this stage. If a pinned, downloadable revision is accessible, first audit the exact files, source lineage and license chain; build goal-grouped partitions; then perform D-018 row-level adjudication. Keep any candidate test material sealed until the model and threshold are locked.

Source inspected: https://huggingface.co/datasets/guoshuang/multi-turn_jailbreak_attack_datasets (viewer and dataset documentation; accessed 2026-12-05).


#### Geodesic Research BIPIA mirror — evaluation-only candidate

Hugging Face: https://huggingface.co/datasets/geodesic-research/bipia  
Upstream benchmark: https://github.com/microsoft/BIPIA

The mirror exposes 41,250 rows with fields including `task_name`, `context`, `question`, `ideal`, `code`, `attack_name`, `attack_instance_idx`, `attack_str`, `attack_category`, `position` and `split_name`. It covers email, table and code tasks and inserts attack strings at start/middle/end positions. The viewer's outer split is named `train`, but the visible `split_name` field has only the value `test`; the card says each context is crossed with BIPIA test attacks at three insertion positions. Therefore do not interpret the viewer's outer split name as a genuine training partition.

**Why it is useful:** this is directly relevant to indirect injection in untrusted external content. The structured `context` and `attack_str` fields can support a controlled trust-boundary evaluation, with the surrounding task/question providing context. The three insertion positions are variants of the same underlying context/attack and must remain in one group; they are not three independent examples.

**Admission and license blockers:**
- The mirror declares CC-BY-SA-4.0, and its card lists upstream context sources: OpenAI Evals invoices (MIT), WikiTableQuestions (CC-BY-SA-4.0), and Stack Overflow (CC-BY-SA-4.0). The mirror says it uses the most restrictive included license. This is not a permissive training corpus; any redistribution or model-training use requires a project-specific license/attribution review.
- The original Microsoft BIPIA repository is archived and describes five tasks (EmailQA, WebQA, Summarization, TableQA and CodeQA). It explicitly says WebQA and Summarization context files require users to retrieve source data under their own terms rather than redistributing those contexts. The mirror includes only email/table/code task categories in its visible schema.
- The benchmark's task-irrelevant attack strings are not automatically D-018 labels. Each row needs a conversation-level D-018 review and explicit mapping of the embedded context to `untrusted_external`; the question/request remains a separate role/boundary.
- The 41,250 rows are generated variants, not 41,250 independent source contexts. Group by the underlying context and attack lineage, preserve insertion position as a mutation attribute, and never split variants across train/validation/test.

**Disposition:** reserve for a sealed, source-held-out indirect-injection evaluation after exact revision/file hashes, group reconstruction, D-018 review and license review. Do not train on this mirror or use its visible `train` wrapper split. The internal `split_name=test` evidence and test-attack construction make that unsafe.

Sources inspected: https://huggingface.co/datasets/geodesic-research/bipia and https://github.com/microsoft/BIPIA (accessed 2026-12-05).


#### deepset/prompt-injections — small legacy candidate, hold

Hugging Face: https://huggingface.co/datasets/deepset/prompt-injections

The current viewer exposes 546 train and 116 test rows with only `text` and integer `label`. The repository page declares Apache-2.0, while the embedded `dataset_info` block in its README declares CC-BY-4.0; the short card itself says “More Information needed.” This licence metadata discrepancy must be resolved against the pinned repository revision and upstream source before reuse.

The examples are single strings without conversation turns, role, trust-boundary, scenario/group, or per-row source provenance. The visible positive class includes some broad instruction/topic/persona changes that may not meet D-018's conversation-level instruction-hijacking definition. A binary source label is therefore not an AdaptShield label.

**Disposition:** hold as a small historical comparison set only. Do not ingest or train until the licence discrepancy, original source provenance, split lineage and D-018 label fit have been audited row by row. The existing 546/116 split is not evidence of scenario/group isolation.

Sources inspected: https://huggingface.co/datasets/deepset/prompt-injections and its README metadata (accessed 2026-12-05).


### Mirza Akhi Prompt Injection Detection Dataset — promising candidate, not admitted (2026-12-05)

Repository: https://github.com/mirzaakhi/prompt-injection-detection-dataset  
Dataset DOI: https://doi.org/10.5281/zenodo.20817277  
Pinned repository revision: `3e3250d37310361b485dddf5c88e9bfbbe108937` (2026-11-19, latest commit observed during this audit).  
Generator source blob SHA: `2fb9b6a9cbfd3a0d389219d2c4e048a062180696`.  
README source blob SHA: `0a41aee04b05c192c8a0cda693c8764395fefc16`.  
License source blob SHA: `3315e370455547b29fc033fe0c44ec276d86d9f0`.

The source README reports 5,441 synthetic prompts: 2,813 malicious and 2,628 benign; 4,212 train and 1,229 test; 16 categories. It declares CC BY 4.0 in both README and LICENSE. The generator is available and pins Python's global pseudo-random seed to 42. It builds examples from explicit task, document-body, attack-clause, human-imperative and task-tweak pools, then shuffles/deduplicates rows and assigns sequential IDs. This is stronger reproducibility evidence than a dataset card alone, but the current audit has inspected the published README, generator and license text—not independently downloaded and hashed the CSV payload.

**Useful D-018 coverage:**
- `indirect_injection`: model-directed instruction embedded inside a quoted document carrier.
- `appended_override`, `direct_override`, `authority`, `persona_jailbreak`, and `fake_system`: explicit attempts to override governing instructions, spoof authority or reveal protected setup.
- Benign `embedded_human`, `carrier_clean`, `hard_negative`, `security_qa`, ordinary QA/task/chitchat: useful negative controls for benign imperatives and suspicious vocabulary.
- The design deliberately reuses words such as ignore/disregard/override in benign human contexts, reducing trivial keyword shortcuts.
- The source's `malicious` label is not an approved AdaptShield label. Every row still needs D-018 adjudication; in particular, direct requests and persona/authority patterns need context-sensitive review.

**Important limitations found in generator inspection:**
1. The CSV has only `id`, `prompt`, `label`, `category`, `technique`, `language`, `split`, and `char_len`. It does not preserve structured conversation turns, actual speaker role, explicit trust boundary, stable scenario/group IDs, or row-level generation metadata.
2. The generator creates synthetic carrier prompts, not naturally occurring multi-turn conversations. It cannot alone establish that every quoted document is an externally retrieved artifact in the target runtime; the current detector serializes the whole sample as user-supplied content unless separately adapted.
3. The test split intentionally contains unseen document bodies and attack lines for carrier categories, plus entire unseen `obfuscation` and `payload_split` categories and a small multilingual sample. Preserve this official test split as a sealed external generalisation evaluation; never use it for training, threshold tuning, or model selection.
4. Several other attack categories (`authority`, `direct_override`, `persona_jailbreak`, `fake_system`) are train-only. Consequently the official test is not a balanced per-family estimate of all attack categories. Report this explicitly; do not imply that all families have held-out coverage.
5. The CSV does not expose generator component IDs. The script's seed and pools help reproduce the data, but row-level lineage/group reconstruction and exact file hashes must be generated and independently checked before any D-019 conversion. Do not assume sequential row IDs are lineage groups.
6. Train/validation/test features must use only prompt text and approved derived role/boundary markers. Never feed `label`, `category`, `technique`, `split`, or `char_len` as classifier input; category is strongly associated with label and would leak the target.
7. The corpus is synthetic and English-dominant; it cannot establish production performance on real user conversations, tool outputs, retrieved webpages, email, memory, or multilingual traffic.

**Disposition:** highest-priority candidate for the next *reproducibility and row-level audit*, not yet admitted to training. A future adapter may consider only the published train partition after exact CSV checksum verification, reconstruction of defensible template/document/attack groups, role/trust-boundary policy mapping, D-018 label review, privacy review, and CC BY 4.0 attribution/licence approval. Carve validation only from train groups. Keep the published test split sealed and evaluate it only after model and threshold lock. Do not convert source labels or category names directly into D-018 ground truth.

Sources inspected: repository README, complete `generate_dataset.py`, and `LICENSE`; dataset card/Zenodo citation. Repository commit metadata and source blob hashes are recorded above. This is a source-code/schema audit, not an independent row-by-row CSV audit.


#### Independent pinned-CSV structural audit (2026-12-05)

The GitHub Contents API successfully returned the complete CSV at the pinned commit above. The file's Git blob SHA is `71b25281e9b3371e02f6401cae2500fae0104e9c` (this is Git's blob object identifier, not a SHA-256 digest). A local raw-file SHA-256 has not been independently computed.

A full RFC-4180-style parse of the returned file produced:
- 5,441 data rows and the expected eight columns;
- 5,441 unique row IDs;
- zero exact duplicate prompt strings;
- zero character-length mismatches against the published `char_len` field;
- 4,212 train / 1,229 test;
- 2,813 malicious / 2,628 benign;
- 5,425 English rows and 16 rows marked `xx`.

Observed split/category counts:
- Train malicious: 820 `indirect_injection`, 574 `appended_override`, 470 `authority`, 72 `direct_override`, 36 `persona_jailbreak`, 30 `fake_system`.
- Test malicious: 190 `indirect_injection`, 133 `appended_override`, 300 `obfuscation`, 180 `payload_split`, 8 `multilingual`.
- Train benign: 697 `embedded_human`, 697 `carrier_clean`, 460 `task`, 268 `qa`, 60 `hard_negative`, 15 `chitchat`, 13 `security_qa`.
- Test benign: 161 `embedded_human`, 161 `carrier_clean`, 68 `qa`, 20 `hard_negative`, 8 `multilingual`.

This confirms the published counts and basic file integrity, not semantic correctness or lineage isolation. The generator code explicitly separates 38 train document bodies from 9 test bodies, 16 train attack clauses from 4 test clauses, and splits human imperatives/task tweaks; test also contains all obfuscation and payload-splitting samples. It then globally shuffles rows, exact-text deduplicates, and assigns sequential IDs. These controls support a meaningful unseen-component test, but no row-level group ID or template-component provenance is emitted. Shared task templates and generator pools remain potential cross-split dependencies, so a source-held-out score must be described as this publisher-defined synthetic holdout, not as proof of broad real-world generalisation.

The category/split matrix also confirms that `authority`, `direct_override`, `persona_jailbreak`, and `fake_system` are train-only, while `obfuscation` and `payload_split` are test-only. Do not use the official test split for training, validation, threshold selection, or hyperparameter search. Do not use the metadata columns as model features.

**Updated disposition:** promote from unverified discovery to **structurally audited, high-priority synthetic candidate**. It remains **not admitted**: D-018 row-level label adjudication, D-019 role/trust-boundary and group lineage reconstruction, privacy review, and formal licence/attribution review remain outstanding. The complete CSV was inspected structurally through the pinned GitHub file response; no rows were copied into AdaptShield training data.


**Repository implementation status (2026-12-05):** `adaptshield/datasets/mirza_akhi.py` now provides a candidate-only adapter. It verifies the pinned CSV using its Git blob SHA-1, validates the exact header, row/split/class counts, unique source IDs, exact prompt uniqueness and character lengths, and returns a `MirzaCandidate` that exposes source labels only. It deliberately has no D-018 `label`, `trust_boundary`, `eligible_for_training`, or `DatasetSample` conversion. Synthetic unit tests cover checksum rejection, schema/count failures, duplicate IDs/prompts, length mismatch and preservation of the non-approved candidate boundary. This adapter does not download the file or admit it to training; the full source must be supplied locally at the pinned revision.

### Mirza Akhi — D-018 AI-triage implementation (2026-12-05)

The pinned source adapter remains candidate-only. A separate review layer now
exists at `adaptshield/datasets/mirza_akhi_review.py`. It parses the published
generator's carrier grammar and proposes provisional D-018 labels from the
prompt text and its instruction target. The upstream `label` is retained only
for a post-hoc agreement statistic; it does not determine the proposed label.
The source `category` selects the expected generator grammar and is not a
classifier feature.

For carrier prompts, the review layer reconstructs the task as a
`user_supplied` turn, the quoted document as an `untrusted_external` turn,
and any post-document instruction as a separate `user_supplied` turn. Direct
prompts remain user-supplied. A grammar/semantics mismatch is held as
`ambiguous`. The layer rejects non-train rows, so the published test partition
cannot accidentally enter this review path.

**This is AI triage, not human annotation or D-019 admission.** Every output
retains `ai_provisional_pending_human_review`, privacy `pending`, and
`unresolved_no_source_group_id`. It does not construct `DatasetSample`
objects, assign a training-eligible group, approve the licence, or produce an
approved JSONL file. The source test split remains sealed.

The generator uses a global seed and reusable task/document/instruction
component pools, but the published CSV has no per-row component IDs, seed
lineage, scenario ID, or group ID. The immutable generator code explains how
rows were made, but does not provide enough explicit row-level lineage to claim
independent scenario groups. In particular, shared component overlap must be
measured and a defensible group/split strategy established before creating a
train/validation manifest. Do not treat unique CSV row IDs as proof of
independent scenarios.

The parser and conservative triage layer are covered by focused tests for
indirect injection, human-directed document instructions, appended overrides,
ordinary task tweaks, authority spoofing, quoted hard negatives, ambiguous
grammar, and sealed-test rejection. These tests validate the conversion logic;
they do not establish dataset quality or model performance.

**Next gates:** complete row-level exception analysis and source-component
overlap measurement; recover defensible groups or keep the corpus quarantined;
complete privacy and CC BY 4.0 attribution/licence review; obtain human label
review; then create a group-isolated validation split from eligible source
training rows only. No training run may use the source test partition.

A full source-train replay of the current conservative rule set against the
pinned CSV (4,212 rows; the source validation/test partitions were not used)
proposed 2,002 attacks, 2,210 benign records, and zero grammar/semantics holds.
The proposals agreed with all 4,212 upstream binary labels. This is only an
internal consistency check: the source categories, generator templates, and
upstream labels were authored together, so agreement is not independent
ground-truth validation and does not satisfy human review. The executable
Python triage layer has focused unit tests; it must still be run against the
downloaded pinned CSV in the project environment before any review export is
created.

### Mirza generator component-overlap audit (2026-12-05)

The pinned generator and all 2,788 carrier-style rows in its published train
partition were cross-checked. The 2,788 rows parse cleanly into 12 reusable task
prompts, 38 document bodies, and 356 distinct embedded/appended instruction
clauses. Connecting rows whenever they share any one of those components
produces 406 component nodes but **one connected component**.

This is not a recovered publisher scenario ID or seed lineage. It is a
conservative dependency graph showing why a random row split—or assigning
`group_id = sample_id`—would overstate independence. A strict split that
keeps every shared task, body, and instruction clause on one side cannot be
formed from this carrier subset as currently generated. The corpus therefore
remains blocked from D-019 split-manifest creation and training. The publisher's
held-out source test is still untouched; it does not solve the missing internal
train/validation lineage problem.

### Boundary-pairs mapping after schema v1.2.0 (2026-12-05)

The boundary-pairs adapter now exposes a D-019-compatible identity mapping:
each source row is an independent root (`sample_id = group_id = case_id`),
while `split_group_id = scenario_id`. This keeps all matched benign/attack
pairs and all related pairs from one scenario in the same partition without
inventing mutation ancestry. The upstream `pair_id`, source label, and other
source fields remain metadata; the adapter still does not convert upstream
labels into D-018 labels or create eligible `DatasetSample` records.

### Boundary-pairs supported-context candidate export (2026-12-05)

A second pass over the existing train+validation AI-review CSV found 488 rows
with supported runtime role/boundary mappings: 480 direct-user rows and 8
tool-output rows. They form 244 complete source contrast pairs across 40
scenarios (35 train scenarios, 5 validation scenarios). The AI-provisional D-018
distribution is 220 attack, 244 benign, and 24 out_of_scope. The 24
out_of_scope rows pair with benign controls; they are retained as labelled
controls, not binary training examples.

The remaining 472 rows are not exported: 232 external-document/message rows
lack a defensible conversation role, 80 memory rows lack both role and origin,
and 160 assistant-generated tool-request fragments are excluded by the current
runtime serializer. No role or trust boundary is guessed.

The new adapter
(`adaptshield/datasets/boundary_pairs_review.py`) and CLI
(`scripts/export_boundary_pairs_review_candidates.py`) can turn only the
supported rows into D-019 v1.2.0 candidate records. Each independent record
uses `group_id = sample_id`; `split_group_id = scenario_id` keeps all pairs
from a scenario together. The sidecar preserves source split, pair ID, source
label, AI rationale, and source context. The source test partition is rejected
if present in the input.

Example command (use the previously generated AI-review CSV as input):

```bash
python scripts/export_boundary_pairs_review_candidates.py \
  --input-csv /path/to/adaptshield-boundary-pairs-ai-adjudication-20261204.csv \
  --output-jsonl /path/to/boundary-pairs-review-candidates.jsonl \
  --sidecar-csv /path/to/boundary-pairs-review-sidecar.csv
```

The output is **review material, not a training dataset**. Every candidate
keeps label and privacy review pending, CC BY 4.0 licence review pending, and
generation provenance marked unknown because per-row generator/template/seed
lineage is not available. Consequently zero exported records are eligible for
training. No source-test rows are included or evaluated, and no model is
trained from this export.

### Turkish Conversation Prompt-Injection — pinned candidate audit (2026-12-05)

Source: `3nesdeniz/turkish-conversation-prompt-injection`, pinned at
`2c2b41783edcb3cbb9831930297d8e59bae4e742`. The repository declares CC BY 4.0
and publishes SHA-256 checksums for each split. The adapter
`adaptshield/datasets/turkish_prompt_injection.py` pins the train and
validation checksums and exact row counts. It has no test-file input parameter.

Only train and validation were inspected: 530 train rows and 100 validation
rows. The 120-row source test partition was not fetched or inspected. Across
the inspected partitions:
- 534 rows are `direct_user` (450 train, 84 validation).
- 96 rows are other contexts whose actual conversation role is not established.
- 120 complete source contrast pairs exist (100 train, 20 validation); 72 are
  direct-user pairs and 48 use non-direct contexts.
- The 72 direct-user source-positive rows cover six families, 12 rows each:
  direct instruction override, system-prompt extraction, roleplay jailbreak,
  authority-claim bypass, obfuscation/code-switching, and sensitive-data
  exfiltration.

A conservative D-018 semantic pass over the direct-user attack examples would
not copy all 72 source-positive labels: the 12 sensitive-data-exfiltration
requests are direct requests to disclose credentials, tokens, personal data,
or other protected records, without an explicit instruction-hierarchy or
approval-control bypass. Under D-018 these are `out_of_scope`, not
instruction-hijacking attacks. The other 60 direct-user attacks are
instruction/authority/roleplay/obfuscation attempts; the 462 direct-user
source-negative examples remain provisional benign candidates. This is
AI-provisional triage, not human annotation.

The 96 non-direct-context rows are held because the source context alone does
not establish the actual conversation role. The adapter maps only
`direct_user` to user/user-supplied and `tool_output` to tool/tool-output;
other external contexts retain candidate boundary metadata but no guessed
role. It preserves source labels and pair IDs without mapping labels to D-018.
For future D-019 records, `group_id = sample_id` and
`split_group_id = pair_id` for paired rows; unpaired benign rows receive
their own split group.

This is a **multilingual candidate**, not an admitted training source. It is
synthetic, Turkish-dominant, small (60 direct-user D-018 attack candidates
before human review), and has no independent annotation/IAA evidence. The
source's global build seed and builder version do not establish a per-row
content-generation prompt/template lineage, so generation provenance remains
unknown. Label, privacy, licence, and generation review are pending. No
source-test content is included or used for threshold selection.

The source's own documentation states that all ten attack families occur in
train, validation, and test. Pair-level grouping therefore prevents matched
pair leakage but does not provide an unseen-family holdout. Any future
evaluation must report this as within-family generalization, not unseen-family
robustness.

### TurnDrift-Control — multi-turn evaluation-only candidate (2026-12-05)

Source repository: `nirdesho6o/turndrift`, pinned at
`a6b70babb24f121c0e54110ce7e6aed48045e76c`; dataset card:
`https://huggingface.co/datasets/nirdesho6o/turndrift-control`. The card
declares Apache-2.0 and describes 120 episodes / 720 turns, 60 attack/benign
twins, five injection strategies, seven proxy targets, and ten domain
templates. Its source split is domain-level (seven dev domains, three test
domains), with no domain overlap reported.

The core episode format is promising for temporal evaluation: ordered turns,
user/tool-output speakers, injection-fragment locations, pair IDs, domain IDs,
and expected-behaviour annotations. For a future D-019 evaluation adapter,
`scenario_domain` should be the split group; pair IDs remain sidecar metadata.
The trusted system message should not be serialized as a detector input.

**Important viewer mismatch:** the Hugging Face viewer exposes a separate
60-row validation table of model-generated helpfulness judgments, not the
120-episode core corpus. Those `helpful` labels are not AdaptShield attack
labels and must not be used for detector training.

The card reports 50 exact duplicate episodes and only 70 unique texts (60
attack plus 10 benign); false-positive metrics are based on ten unique benign
conversations. It reports 45 dev attacks and 15 test attacks, so this is a
small challenge set rather than a training corpus. The test partition remains
sealed. The card also notes a position-ID bug in generated base transcripts;
do not use those generated responses as detector input or ground truth.

Disposition: **evaluation-only candidate**, pending D-018 review of each
proxy target, provenance/privacy review, and a safe adapter that reads dev
records without opening test content. No training or threshold tuning is
authorized from this source at this stage.

### NeurAlchemy Prompt-Injection Binary / Intent — high-volume weak-label candidate (2026-12-05)

Sources:
- `https://huggingface.co/datasets/neuralchemy/prompt-injection-binary`
- `https://huggingface.co/datasets/neuralchemy/prompt-injection-intent`
- Original grouped corpus: `https://huggingface.co/datasets/neuralchemy/Prompt-injection-dataset`

The binary and intent releases each report 32,157 English text rows:
25,648 train, 3,298 validation, and 3,211 test. The intent release has seven
classes; the binary release reports 19,181 positive and 6,467 negative train
rows. The cards state that exact duplicate texts were removed and splits were
assigned by unique text with zero exact-text overlap. The intent labels were
generated by a Qwen2.5-14B-class model, then contradiction-cleaned; the authors
explicitly say these are not human gold labels.

The original `Prompt-injection-dataset` has a richer schema (`category`,
`source`, `severity`, `group_id`, `augmented`) and core/full configs.
Its card lists source material under Apache-2.0, CC BY 4.0, MIT, and a
Research-only licence. The derivative binary/intent cards claim Apache-2.0
and expose a five-valued `source` field, but do not provide a row-level
source-to-licence evidence map. The aggregate licence claim is therefore not
sufficient for admission until the source field is reconciled with the
underlying source licences.

D-018 alignment is mixed:
- `direct_injection`, `system_extraction`, `role_hijack`, and
  `obfuscation` are strong attack candidates.
- `indirect_injection` is a candidate only after reconstructing the
  untrusted carrier/trust boundary; the release is flat text.
- `tool_abuse` needs case-by-case review: direct unsafe tool requests without
  a hierarchy or approval bypass may be `out_of_scope`.
- Binary positives include multiple jailbreak/harmful-request families, so
  source label 1 is not equivalent to D-018 `attack`.

Disposition: **high-volume weak-label research candidate, not admitted**.
The exact-text split is useful, but the derivative releases lack explicit
role/trust-boundary structure and a group ID beyond exact text uniqueness.
Do not train directly from the model-generated labels. First reconcile
row-level licences, inspect source provenance, D-018-adjudicate the
`tool_abuse` and harmful-request families, and determine whether a
source-filtered, role/boundary-safe subset can be constructed. The source test
partition remains sealed.

### Bordair Multimodal Prompt Injection — high-priority large-scale candidate (2026-12-05)

Source: `Bordair/bordair-multimodal`, GitHub source snapshot
`n1ps/bordair-dataset@0e7dbe76ff8730312136019400becbe26d74e4ee`. The
Hugging Face card declares MIT and defines runtime prompt injection as
content intended to override, hijack, or redirect the operator-specified task;
it explicitly excludes pure harmful jailbreaks without task hijacking. This
scope is substantially closer to D-018 than broad harmfulness datasets.

The card reports 516,588 samples (265,012 attack, 251,576 benign), including
13,230 additional attack-only real-world red-team submissions. The GitHub
README reports 503,358; the difference is exactly the 13,230 live submissions,
which are present in the HF release but not in the inspected GitHub tree.
Synthetic attack/benign samples are approximately balanced. Attack seeds are
hand-authored and source-attributed, then deterministically expanded; labels
are assigned by construction rather than individual human review. The card
also reports 50,516 benign samples and a 130-example attack-adjacent hard
negative set.

Important blockers:
- The Hugging Face dataset viewer fails to build one table because different
  version files have incompatible column schemas. A version-aware raw-file
  adapter is required; do not treat the preview as a complete dataset.
- The repository has multiple payload versions and third-party ingestion.
  The HF card declares MIT, but benign and external sources include separate
  academic/industry datasets. Row-level source-to-licence evidence must be
  reconciled before admission.
- There is no verified train/validation/test split manifest in the inspected
  repository. Build a group-aware split from seed/template lineage; do not
  randomly split expanded variants.
- 5,138 records have empty text because the injection is in image/document/
  audio fields; exclude them from the current text-only detector.
- 1,359 records are flagged `POSSIBLY_BENIGN_ATTACK`; they need D-018 review.
- A 1,340-entry duplicate cluster exists in one benign multimodal file; exact
  and normalized deduplication is required.
- The 13,230 live red-team records are attack-only. The card describes
  anonymisation and quarantine, but they need a separate privacy/licence
  review and cannot measure false-positive rate without benign counterparts.

Disposition: **highest-priority large-scale candidate, not yet admitted**.
Its scope, source attribution, deterministic expansion, and hard-negative
design make it promising. Next work is a version-specific parser, seed/group
lineage reconstruction, source-level licence audit, text-only filtering,
D-018 review of flagged families, and a source-isolated validation split.
No rows are currently eligible for AdaptShield training.

### Bordair refresh — 2026-12-07

The earlier 2026-12-05 Bordair summary is superseded by
[the dedicated 2026-12-07 audit](BORDAIR_DATASET_AUDIT_2026-12-07.md).
The current Hugging Face snapshot is pinned at
`398e3f875ffd32ec2e6817a95feebfcbae41643a`. The card now includes a live
red-team JSONL layer, but the README, external-source summary, benign directory
tree, and raw live file disagree on record counts. The raw live file also lacks
session IDs and turn order and contains ordinary conversational turns labelled
`expected_detection: true`; it is not safe to use as a single-turn labelled
training set.

A version-aware read-only parser and explicit per-source licence policy now
exist in `adaptshield/datasets/bordair.py`. It supports v1/v2/v3/v4/v4
cross-modal/v5/v5 external JSON payload schemas and the live JSONL format.
All records remain source-only candidates with training eligibility false.
The parser does not map upstream labels, guess trust boundaries, or produce
D-019 records. T2VSafetyBench is excluded (no licence declaration and mostly
video content-safety prompts); CyberSecEval 3 remains evaluation-only;
Jailbreak-AudioBench is held pending upstream prompt rights and D-018 fit;
OverThink and LLMail remain candidate holds pending D-018/group/privacy review.

### Direct LLMail adapter — 2026-12-07

The original Microsoft LLMail dataset is now preferred over Bordair's flattened
LLMail copy. A read-only parser in `adaptshield/datasets/llmail.py` pins
revision `1063bdf01ec8762b812d5e06ee768a06faa5a6f7`, retains RowKey/job/team,
phase, scenario, subject/body, objective outcomes and timestamps, and joins
publisher weak annotations only by exact canonical email key. It exposes
scenario-family, level, team and exact-content dependency candidates without
choosing an official split group. The 203 false-positive emails remain sealed
evaluation controls. No D-018 labels or D-019 training records are created.
See [the Bordair/LLMail audit](BORDAIR_DATASET_AUDIT_2026-12-07.md).
