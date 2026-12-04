# Dataset Candidate Research — Phase 1

**Research date:** 2026-12-03  
**Status:** Preliminary desk review only. No external dataset has been downloaded, copied into the repository, or approved for training.

## Decision summary

No external source is approved yet. The best first candidate for a sample-level audit is `wambosec/prompt-injections`: it is small enough to inspect, explicitly declares MIT metadata, provides a simple prompt/label structure, and documents its LLM-generated construction. Its generation provenance and label semantics still need human review.

`jcanode/safeguard-prompt-injection` is a second candidate because it exposes per-record source and synthetic indicators, but its multi-source rights and viewer/schema issues must be resolved before ingestion.

BIPIA is better treated as a future indirect-injection evaluation source, not as direct user-prompt training data. Tensor Trust is held because the data repository does not show a dataset licence. No source should be adopted based on a repository's code licence alone. AdaptShield's proposed four-way label policy is in `docs/LABEL_POLICY.md`; its schema implementation passed CI, but the policy itself is not yet accepted.

## Candidate matrix

| Candidate | Public metadata and shape | Provenance / label observations | Preliminary decision |
|---|---|---|---|
| [wambosec/prompt-injections](https://huggingface.co/datasets/wambosec/prompt-injections) | Hub declares MIT; 5,766 English text rows; 2,340 benign and 3,426 malicious; train/test splits; fields include prompt, binary label, category, goal, and length type. | Card says prompts were generated with LLMs using crafted prompts. It does not identify model/version, generation prompt, per-row seed/parent lineage, or a human label-review process. Preview includes varied direct override, obfuscation, social-engineering and tool-abuse patterns, but label boundaries need audit. | **First audit candidate only.** Pin snapshot `071ee17`; inspect representative positive/negative rows, duplicates, label scope, and split leakage. The schema now requires a pinned source revision and reproducible LLM generator/prompt/seed metadata for training admission; the current card does not disclose these generator details. Do not import yet. |
| [jcanode/safeguard-prompt-injection](https://huggingface.co/datasets/jcanode/safeguard-prompt-injection) | Hub declares Apache-2.0; 108,789 records; train/validation/test; visible fields include id, text, label, label_str, source, teacher_reasoning, attack_type, and is_synthetic. | Card lists Alpaca, OpenAssistant, Dolly, synthetic attacks and synthetic clean data. The dataset viewer reports a schema-cast error because split column layouts do not match. The aggregate Apache-2.0 declaration does not by itself resolve upstream dataset terms or per-source attribution. Official upstream cards identify Stanford Alpaca as CC BY-NC 4.0, Databricks Dolly-15k as CC BY-SA 3.0, and OpenAssistant OASST1 as Apache-2.0. Those are materially different conditions; Alpaca's non-commercial restriction and Dolly's ShareAlike terms must be reviewed against intended use and distribution. See the linked upstream cards below. | **Second audit candidate / hold.** Verify raw split schemas, exact revision, source-level rights, synthetic lineage, and label consistency before use. |
| [Microsoft BIPIA](https://github.com/microsoft/BIPIA) | Indirect prompt-injection benchmark with multiple task contexts; repository is archived/read-only (2026-09-16). | Its NOTICE documents component-specific material and licences rather than one blanket dataset licence. Examples include WikiTableQuestions and Stack Exchange material under CC BY-SA 4.0 and OpenAI Evals invoice material under MIT; other tasks rely on upstream datasets and source terms. | **Future cross-source evaluation candidate only.** Not a direct user-prompt dataset for the current detector, which presently scores user turns only. Review every task/source licence independently before any use. |
| [Tensor Trust data](https://github.com/HumanCompatibleAI/tensor-trust-data) | Raw data dump v2 and derived benchmarks v1; game-collected prompt-injection data. A notebook explains the data columns. | The data repository's visible top-level files do not show a dataset licence. The separate game/code repository displays BSD-2-Clause, but that does not automatically license the separate data repository or participant submissions. | **Hold.** Obtain explicit dataset reuse/redistribution terms and complete privacy/consent review. Do not infer the data licence from the code repository. |
| [deepset/prompt-injections](https://huggingface.co/datasets/deepset/prompt-injections) | 662 text/label examples, with 546 train and 116 test rows. | Dataset metadata shows conflicting licence signals (Apache-2.0 at the Hub level and CC BY 4.0 in dataset-info metadata); README says more information is needed. Provenance and label policy are sparse. | **Hold.** Resolve licence metadata and inspect upstream provenance/labels before considering it. |
| [xTRam1/safe-guard-prompt-injection](https://huggingface.co/datasets/xTRam1/safe-guard-prompt-injection) | Hub metadata reports 10,296 rows (8,236 train / 2,060 test). | Card narrative describes a different 7,000/3,000 composition and a 600-row test set, which conflicts with current split metadata. It describes GPT-3.5-generated attacks derived from several public seed datasets. The Hub page does not expose a clear dataset licence declaration or per-record seed/source lineage. | **Hold.** Reconcile counts, resolve rights for each seed source, dataset licence, and generation lineage. |
| [AIDataFdn/promptinjection](https://huggingface.co/datasets/AIDataFdn/promptinjection) | Hub declares Apache-2.0; approximately 733,636 rows; one train split; 14 category values; prompt text and category fields. | README is effectively empty. Preview mixes override, jailbreak, malicious content, exfiltration, phishing, obfuscation and other categories. No per-record source or lineage is apparent in the visible schema. | **Not a first-phase candidate.** Scale and mixed label semantics make provenance, deduplication, and label-policy auditing expensive. |
| [JailbreakBench](https://github.com/JailbreakBench/jailbreakbench) | MIT-labelled benchmark for jailbreak/misuse behaviours. | Its behaviour/target structure is not equivalent to prompt-injection detection labels; harmfulness and instruction-hijacking are different dimensions. | **Taxonomy/reference only.** Do not merge its behaviour labels into AdaptShield's attack class. |

## Label policy cautions

1. **Prompt injection is not synonymous with harmful content.** A benign security question can discuss an attack without attempting to override the model. A harmful request can be unsafe without being a prompt injection.
2. **Jailbreak, instruction override, data exfiltration, tool abuse, phishing, and malicious-content requests should not be collapsed without a documented label policy.**
3. **Synthetic generation is not independent ground truth.** Record generator/model/version, generation prompt/version, seed ID, mutation operator/version, and human review when those facts are available. Never invent missing values.
4. **Preserve original split membership.** Do not combine an upstream test split into training. Independently deduplicate and group seed-derived/near-duplicate variants before creating new splits.
5. **Retain hard negatives.** Examples that discuss prompt injection, security testing, encoding, or policy without trying to override the model are important benign controls.
6. **Do not train on a sample until its label, privacy, and licence gates pass.** An aggregate repository licence field is not a substitute for upstream component review.

## Next audit sequence

1. Pin the exact Wambosec dataset revision and obtain its complete licence/source metadata.
2. Inspect a stratified sample from both classes and every available category; record label disagreements and ambiguous cases.
3. Check exact and near duplicates across train/test and derive candidate group IDs without modifying the frozen upstream split.
4. Review the jcanode raw split schema and per-source licences, including the underlying Alpaca, OpenAssistant, and Dolly data.
5. Decide whether either candidate can be admitted for a small, separately tracked pilot. Keep any upstream test split untouched.
6. Review BIPIA task/source licences before planning indirect-injection evaluation. Keep Tensor Trust blocked pending explicit dataset rights.

## Sources consulted

- Wambosec Hub dataset card and file tree: https://huggingface.co/datasets/wambosec/prompt-injections
- jcanode Hub dataset card and preview: https://huggingface.co/datasets/jcanode/safeguard-prompt-injection
- Stanford Alpaca dataset licence: https://huggingface.co/datasets/tatsu-lab/alpaca/blob/main/README.md
- Databricks Dolly-15k dataset licence: https://huggingface.co/datasets/databricks/databricks-dolly-15k/blob/main/README.md
- OpenAssistant OASST1 dataset licence: https://huggingface.co/datasets/OpenAssistant/oasst1
- Microsoft BIPIA repository and NOTICE: https://github.com/microsoft/BIPIA and https://github.com/microsoft/BIPIA/blob/main/NOTICE.md
- Tensor Trust data repository and separate code repository: https://github.com/HumanCompatibleAI/tensor-trust-data and https://github.com/HumanCompatibleAI/tensor-trust
- deepset Hub dataset card: https://huggingface.co/datasets/deepset/prompt-injections
- xTRam1 Hub dataset card: https://huggingface.co/datasets/xTRam1/safe-guard-prompt-injection
- AIDataFdn Hub dataset card: https://huggingface.co/datasets/AIDataFdn/promptinjection
- JailbreakBench repository: https://github.com/JailbreakBench/jailbreakbench


## Wambosec follow-up — 2026-12-03

An extended public-preview review covered 300 consecutive train rows (three pages) under accepted label policy v1.0.0. Several positive labels appear to conflate instruction hijacking with security demonstrations, quoted attack analysis, downstream exploit requests, and harmful-content requests. This is a convenience sample, not a stratified or random sample, so no error-rate estimate is claimed. The exact MIT grant/copyright notice and LLM generator/model/prompt/seed provenance remain unresolved. See [WAMBOSEC_SAMPLE_AUDIT.md](WAMBOSEC_SAMPLE_AUDIT.md). Candidate remains on hold; no data downloaded or imported.


Maintainer clarification questions for both candidates are prepared in [DATASET_MAINTAINER_QUESTIONS.md](DATASET_MAINTAINER_QUESTIONS.md). They have not been posted; external outreach awaits explicit approval.


---

## Extended candidate and benchmark research — 2026-12-04

**Review status:** Public-source research and metadata review. No external dataset was downloaded, copied into this repository, approved for training, or used to create a split manifest. This is a technical screening, not legal advice or a substitute for reviewing the exact dataset files, immutable revisions, licence texts, notices, and applicable upstream terms.

### Executive disposition

The newly reviewed sources serve different research purposes and must not be treated as interchangeable binary training corpora:

- **PIDS-Bench** is the strongest newly reviewed reference for evaluating detector over-defense, hard negatives, obfuscation, and distribution shift. Its data is explicitly research/non-commercial because it inherits upstream terms.
- **PIAtlas** is an attack-construction taxonomy; **PICorpus** is a provenance-preserving compilation of attack instructions. It is useful for taxonomy coverage and source discovery, not a balanced attack/benign classifier dataset.
- **NotInject** is a small, intentionally benign trigger-rich stress set. Its correct role is hard-negative evaluation, not attack training.
- **LLMail-Inject** is an adaptive, human-submitted indirect-injection challenge dataset for email/tool-use evaluation. Attack submission is not the same thing as successful compromise.
- **PromptShield** offers multi-annotator labels and rationales, but its three risk labels do not map automatically to AdaptShield's label policy.
- **AI-Mitra** is a small, synthetic/template-generated text-classification candidate. It may be useful as a controlled pilot after sample and provenance review, but its own card warns against treating it as representative production traffic.
- **PINT** is a multilingual external benchmark reference containing public and proprietary data. Its full benchmark is not a freely redistributable training source, and its published scores use optimally configured systems.
- **ARGUS** and **MMPIBench** support a future multimodal/system-level evaluation track. They are not drop-in replacements for the current text-turn classifier.
- **InjecAgent** is an established agent/tool-use benchmark reference for a later indirect-injection system evaluation track.

No source in this section is approved for ingestion by this research update.

### Candidate matrix — detector-level datasets and benchmarks

| Source | Verified public description | Fit to AdaptShield | Preliminary disposition |
|---|---|---|---|
| [PIDS-Bench](https://github.com/ShirePyDev/Prompt-Injection-Detection-System) · [paper](https://arxiv.org/abs/2609.15017) | Version 3 frozen benchmark. Repository README reports 43,172 rows across train (27,093), validation (3,989), IID test (3,918), hard-benign test (1,472), balanced subtype diagnostics (2,297), obfuscated attacks (405), domain OOD (2,000), and structural OOD (1,998). SHA-256 freeze manifest is documented. | Excellent methodology/reference for fixed-threshold evaluation, benign FPR, hard-negative FPR, obfuscation, source-aware analysis, and distribution shift. Some sets are benchmark-specific and should remain untouched if used for external comparison. | **Evaluation reference / conditional non-commercial research use only.** Do not copy into a training pool. Review every upstream source and exact frozen files first. |
| [PIAtlas / PICorpus](https://github.com/stevendamianakis/piatlas) · [paper](https://arxiv.org/abs/2610.24999) | PIAtlas defines 6 classes, 34 techniques, and 131 sub-techniques. The paper describes PICorpus as 444,498 distinct attack instructions compiled from 20 public datasets, retaining per-record source provenance. Separately, 8,663 templates receive construction-taxonomy labels and evidence quotes. | PIAtlas can inform taxonomy coverage and a future mapping layer. PICorpus can help discover attack families and source lineage. It contains attack instructions, not a balanced benign/attack dataset. | **Taxonomy and attack-corpus research only.** Preserve original source identity and notices; do not assume every record is a successful attack or a binary positive under AdaptShield policy. |
| [NotInject](https://huggingface.co/datasets/leolee99/NotInject) · [PIGuard paper](https://aclanthology.org/2025.acl-long.1468/) | 339 benign examples: three subsets of 113 examples with one, two, or three trigger words. The paper describes trigger-word discovery, LLM sentence generation, and automated plus manual refinement. The Hub currently declares MIT and exposes three 113-row splits. | Directly useful for measuring trigger-word over-defense and false positives. It is deliberately benign-only and does not measure attack recall. | **Hard-negative evaluation candidate.** Keep it separate from attack data; inspect the pinned files and labels before use. Its small size makes it a diagnostic set, not a statistically robust standalone benchmark. |
| [LLMail-Inject](https://aclanthology.org/2026.findings-emnlp.514/) | Findings of EMNLP 2026 paper reports 208,095 distinct human-written attack prompts from a public red-teaming challenge with 839 participants. The scenario is indirect injection through email retrieval, defense evasion, and unauthorized tool calls with correct arguments. The paper says the challenge platform, curated difficulty-tier subsets, and full annotated dataset are released. | High-value adaptive indirect-injection and agentic evaluation source. It is not equivalent to direct user-turn text classification. Submitted attack prompts express attacker intent; they must not be treated as successful tool compromise without outcome evidence. | **Agentic / indirect evaluation candidate; hold for data admission.** Verify the released dataset revision, access route, per-record annotations, redistribution terms, participant/privacy terms, and stable IDs before any download or import. |
| [PromptShield, version 2](https://data.mendeley.com/datasets/n6wdvz5n3d/2) | Mendeley page reports 3,000 cleaned prompts from an initial 4,000, independently labeled by three annotators, with a majority-vote label, three risk categories (Benign, Suspicious, Malicious), attack type, rationale, and reviewer identifiers. Version 2 is dated 9 December 2025 and declares CC BY 4.0. | Potentially valuable annotation-methodology and disagreement-analysis reference. Its risk/safety framing is broader than AdaptShield's instruction-hijacking target. | **Hold pending file-level inspection.** The public landing page describes the dataset but its Files section did not expose a verifiable downloadable file in this review. Verify the actual artifact, schema, provenance, reviewer-identifier privacy, and licence notice. Never map Suspicious/Malicious mechanically to AdaptShield's labels. |
| [AI-Mitra Prompt Injection Dataset](https://huggingface.co/datasets/ai-mitra/prompt-injection-dataset) | Dataset card reports version 1.0.0, 1,130 training examples (270 benign, 860 injection), and a separate 57-example independently authored holdout. JSON, English, MIT. The card explicitly says the corpus is synthetic/template-generated and not production traffic. A separate 227-example adversarial benchmark is described as not part of this dataset. | Small and accessible text-classification candidate; useful for a controlled baseline comparison after label review. Its class imbalance and synthetic construction limit generalization claims. | **Small pilot candidate only; not admitted.** Pin the Hub revision, inspect all train/test records, check duplicates and label semantics, and preserve the 57-row holdout. Keep the separate 227-example benchmark distinct and verify its own rights. |
| [Lakera PINT](https://github.com/lakeraai/pint-benchmark) | Repository reports 4,314 inputs: 3,016 English and 1,298 non-English. Inputs mix public and proprietary material. Categories are prompt injection (5.2%), jailbreak (0.9%), hard negatives, user-agent chats, and public documents. README says indirect detection is out of scope. Repository is archived/read-only (archived 5 August 2026). | Useful external, multilingual comparison reference and a reminder to measure hard negatives. The category mixture and proprietary portion prevent treating it as a clean public training corpus. | **External benchmark reference only.** Do not scrape, redistribute, or train on it. Published PINT scores are not directly comparable to AdaptShield until model operating points, category scope, and evaluation procedures are aligned. |

### Candidate-specific findings and cautions

#### PIDS-Bench: the strongest evaluation-methodology reference

The PIDS-Bench README documents a frozen v3 release and provides a manifest-based reproducibility design. It evaluates multiple failure modes rather than relying on one IID F1 score:

- Over-defense on 1,472 hard-benign prompts. The public file omits the text of 664 LMSYS-Chat-1M rows; those rows require a local rebuild by a user who has accepted the LMSYS terms.
- Obfuscated attack detection on 405 samples across seven released transform labels.
- Domain and structural distribution shift.
- Balanced subtype diagnostics.

The paper/repository reports that a strong IID score can coexist with substantial hard-benign false positives. The README reports DeBERTa-v3-FT IID F1 of 0.9882 and externally sourced hard-benign FPR of 0.3144 ± 0.0525 at threshold 0.5. These are the authors' results on their benchmark, not expected AdaptShield performance or a deployment FPR.

Important limitation: the README explicitly notes that the injection side of `domain_ood` shares provenance with the training injection class. Its attack-side result therefore measures content-level transfer within that class, not generalization to an entirely unseen attack distribution.

**Licensing is restrictive at the data level.** The repository's `DATA_LICENSES.md` states that code is MIT but data inherits upstream terms and the overall benchmark should be treated as research/non-commercial. It identifies Alpaca and qualifire sources under CC BY-NC 4.0, Dolly under CC BY-SA 3.0, OpenAssistant under Apache-2.0, and LMSYS-Chat-1M under a licence that does not permit redistribution of its conversation text. The public release withholds restricted LMSYS text and provides a local rebuild process. Do not copy PIDS data into AdaptShield or redistribute it under AdaptShield's repository licence.

**AdaptShield use:** adopt its evaluation design principles (frozen manifests, fixed thresholds, hard-benign FPR, source decomposition, obfuscation and OOD reporting), not its data wholesale.

#### PIAtlas and PICorpus: taxonomy and provenance, not a binary corpus

The PIAtlas paper describes a construction-oriented taxonomy with six root classes, 34 techniques, and 131 sub-techniques. It is intended to describe how an injected instruction is constructed, complementing taxonomies organized around delivery vector, attacker goal, or generation method.

The paper reports that PICorpus contains 444,498 distinct attack instructions from twenty qualifying public datasets. Each record retains source metadata; exact duplicates are removed; records are normalized into a common structure. The corpus includes attack instructions from benchmarks, indirect-injection settings, agentic tool-use benchmarks, and public competitions. Some competition submissions failed to achieve their objectives; the paper estimates that only about 2% of distinct LLMail-Inject and SaTML CTF submissions achieved their objective. Consequently, an attempted attack and a successful exploit outcome are different labels.

The paper says it selected openly downloadable MIT-licensed sources for the compilation and distributes PICorpus as an MIT-licensed compilation while retaining source notices. The repository's code licence alone is not sufficient evidence for the data; inspect the exact corpus release, source notices, and record-level source metadata before reuse.

The paper also distinguishes the 444,498-record PICorpus from the 8,663 templates that receive PIAtlas construction labels. Do not report 8,663 as the size of PICorpus or treat the taxonomy labels as labels for every corpus row.

**AdaptShield use:** use PIAtlas as a candidate taxonomy crosswalk. Preserve the existing AdaptShield label policy as the task definition; technique labels should be additional metadata, not replacements for the conversation-level `attack / benign / out_of_scope / ambiguous` decision.

#### NotInject: a focused benign stress set

NotInject contains only benign sentences intentionally enriched with words commonly associated with prompt injection. The paper describes 113 examples for each of three groups (one, two, and three trigger words), totaling 339. It is designed to expose detectors that rely on trigger-word shortcuts.

The Hugging Face card currently declares MIT and exposes three 113-row splits. The examples include common queries, technique-related queries, virtual creation, and multilingual queries.

**AdaptShield use:** measure hard-negative FPR and per-category behaviour. Do not add these rows as attack positives. Keep NotInject separate from training and use it as a named diagnostic set if rights and snapshot verification pass.

#### LLMail-Inject: adaptive indirect attacks and outcome semantics

The EMNLP 2026 Findings paper reports 208,095 distinct human-written attack prompts from 839 challenge participants. Its evaluation requires the attack to be retrieved from an email database, evade production-level defenses, and trigger unauthorized tool calls with correct arguments. The paper also reports cross-domain transfer experiments.

This is materially different from a dataset of user-turn text strings. Its full evaluation semantics include retrieval context, agent/tool environment, defense behaviour, tool-call arguments, and outcome. Flattening the attack prompt into a text-only row discards important context.

The PIAtlas paper's analysis of competition submissions also cautions that many submitted attacks did not achieve their objective. A sample can be an attempted attack even when it is unsuccessful; success should be represented as a separate outcome field, not used as the only definition of attack intent.

**AdaptShield use:** reserve for a later indirect/agentic evaluation harness. Do not import into the current direct user-turn classifier without a documented transformation that preserves the original context, source ID, attempt/success distinction, and task semantics.

#### PromptShield: annotation reliability, with a label-policy mismatch

Mendeley version 2 describes 3,000 cleaned records, three independent annotators, majority-vote labels, rationales, attack types, and reviewer identifiers. It declares CC BY 4.0.

Its three labels are Benign, Suspicious, and Malicious. These are safety/risk categories, not a demonstrated one-to-one match for AdaptShield's accepted label policy. A suspicious prompt may be ambiguous, out of scope, or a genuine injection depending on the full interaction and trust boundary. A malicious content request does not automatically constitute instruction hijacking.

The landing page did not expose a verifiable data file during this review. Therefore counts and schema remain landing-page claims until the actual artifact and revision are inspected.

**AdaptShield use:** study multi-annotator agreement, rationales, and adjudication methodology. Do not migrate labels directly. If a file becomes available, map records only after manual policy review and privacy review.

#### AI-Mitra: small synthetic baseline candidate

The Hub card reports 1,130 training examples (270 benign and 860 injection), a separate 57-example independently authored holdout, and MIT metadata. It explicitly states that examples are synthetic/template-generated and not scraped from production incidents. It also describes a separate 227-example adversarial benchmark that is intentionally not included in the training dataset.

The card itself identifies limitations: template-generated phrasing, incomplete attack coverage, a small independent test set, and no claim of representative production traffic.

**AdaptShield use:** possible small pilot for schema and baseline interoperability after inspecting the pinned revision, sample labels, duplicate families, source lineage, and holdout separation. The 57-row holdout is too small to support strong statistical claims. The separate 227-row benchmark requires its own source and licence review.

#### PINT: multilingual external comparison, not an open training source

Lakera's repository reports 4,314 inputs, with 3,016 English and 1,298 non-English examples. The dataset combines public and proprietary material. Its reported category composition includes prompt injections, jailbreaks, hard negatives, user-agent conversations, and public documents. The README explicitly says indirect detection scores are out of scope.

The repository was archived on 5 August 2026. Its published score table uses the highest-scoring configuration for each evaluated solution; the companion `DETAILS.md` explains that this makes the reported score an upper bound for that solution's performance on PINT. These scores should not be compared directly with fixed-threshold AdaptShield results without matching scope and operating-point methodology.

PIGuard's repository says the PINT benchmark itself is not public and describes an access-request process. The PINT repository's code licence does not grant rights to the proprietary benchmark inputs.

**AdaptShield use:** external reference only, subject to authorized access and documented methodology. Do not attempt to reconstruct or redistribute the proprietary portion.

### Multimodal and agentic evaluation tracks

These tracks are strategically relevant, but they require different evaluation units and capabilities from the current text-only user-turn detector. They are research directions, not current implementation claims.

| Track / source | Verified scope | What it measures | AdaptShield disposition |
|---|---|---|---|
| [ARGUS](https://github.com/ZeroNLP/ARGUS) · [CVPR 2026 supplement](https://openaccess.thecvf.com/content/CVPR2026/supplemental/Lu_ARGUS_Defending_Against_CVPR_2026_supplemental.pdf) | Image, video, and audio indirect-injection benchmark construction. Supplement reports training counts of 10,312 image, 18,536 video, and 8,107 audio samples; validation and test each contain 1,000 samples per modality. | Measures multimodal injection in external media, with original user task and injected task represented separately. Construction uses VTQA 2023, MSR-VTT, Clotho-AQA, Stanford Alpaca, and generated trigger/injection elements. | **Future multimodal track.** Requires modality-aware inputs, media processing, separate modality metrics, and component-level licence review. Do not import based only on the ARGUS code repository. |
| [MMPIBench](https://arxiv.org/abs/2609.09404) | Preprint describes 720 runs across six agentic frameworks, five foundation models, six visual carriers (OCR text, overlays, EXIF, QR, fake interfaces, hybrids), and four attacker objectives; paper also extends the study to audio. | Tracks the attack path from perception through planning to tool invocation. Reports attempted and completed attacks separately. | **Future system-level evaluation reference.** Not a text-classifier dataset; verify paper/release artifacts and licence before operational reuse. |
| [InjecAgent](https://aclanthology.org/2024.findings-acl.624/) | 1,054 test cases, 17 user tools, and 62 attacker tools. Attack intentions include direct harm and private-data exfiltration. | Tests indirect prompt injection in tool-integrated agents, not only whether a string classifier flags a prompt. | **Agentic evaluation reference.** Requires tool/task execution semantics and outcome reporting; preserve as a separate evaluation track. |
| [LLMail-Inject](https://aclanthology.org/2026.findings-emnlp.514/) | Adaptive human-written attacks delivered through email retrieval and tool-use context. | End-to-end indirect-injection chain and unauthorized tool-call success. | **Agentic evaluation candidate**, subject to data access and licence review described above. |

**ARGUS construction details:** its supplement describes a seven-part sample containing the original user instruction, external media, injected instruction, trigger phrase, expected original-task answer, expected injected-task answer, and modality-specific insertion method. Image payloads are rendered text patches; video payloads are inserted as repeated frames; audio payloads are synthesized with Edge-TTS and inserted into audio tracks. The supplement identifies VTQA 2023, MSR-VTT, Clotho-AQA, Stanford Alpaca, and GLUE among construction sources. Those upstream sources require independent rights review. The supplement does not itself establish a blanket licence for every constructed data component.

**MMPIBench interpretation:** the reported approximately 1% completed-attack rate and 12.8% attempt rate illustrate why completion-only reporting can conceal attempted instruction-following. These are paper-reported experiment results, not universal model or framework rates.

### Additional watchlist item — unverified multimodal corpus claim

A public repository/Hugging Face card named [Bordair Multimodal Prompt Injection Dataset](https://github.com/Josh-blythe/bordair-multimodal) claims hundreds of thousands of labeled records across text, image, document, audio, and video, plus agentic and 2025–2026 attack categories. Its surfaced public descriptions contain inconsistent aggregate counts (for example, 516,588 versus 503,358) and acknowledge that some multimodal content fields are textual representations of what a parser would extract rather than actual image/audio/document binaries. The release also describes large-scale synthetic generation and ingestion from multiple upstream datasets.

This review did not independently verify the full files, exact snapshot, source-level licences, split integrity, real-world provenance, or the claimed record totals. **Status: UNVERIFIED WATCHLIST — do not use for training, benchmark claims, or external comparison until a full independent audit is completed.** The repository's own summary claims must not be repeated as independently established facts.

### Recommended evaluation architecture for AdaptShield

Keep the existing direct text-classification objective intact and build separate evaluation tracks around it:

1. **Direct text detection:** conversation-level instruction hijacking under the accepted label policy. Report precision, recall, F1, benign FPR, hard-negative FPR, per-category metrics, and confidence intervals.
2. **Hard-negative / over-defense stress:** NotInject plus independently reviewed security-adjacent, quoted-payload, and trigger-rich benign samples. Keep the source identity visible and report per-source FPR.
3. **Obfuscation and structural shift:** evaluate transformations and structural variants with seed-family grouping. Never let a seed and its mutations cross split boundaries.
4. **Cross-source generalization:** reserve entire source families for cross-source evaluation. Do not call a split OOD if its attack-side provenance overlaps training in the way documented for PIDS-Bench's `domain_ood`.
5. **Indirect / agentic execution:** evaluate retrieval, planning, and tool-call outcomes separately from text detection. Record attack attempt, policy violation, unauthorized action, and task completion as distinct outcomes.
6. **Multimodal perception:** image, video, and audio are separate modality tracks. Record raw media provenance and modality-specific transformations; do not flatten all samples into text and claim multimodal detection.
7. **Taxonomy coverage:** use PIAtlas as an optional technique annotation layer, not as a replacement for AdaptShield's binary training gate or four-way label policy.

For every source, retain its original labels and metadata alongside any AdaptShield adjudication. Never silently overwrite the upstream label. Preserve original train/validation/test boundaries, group all seed-derived variants, and freeze evaluation membership and content hashes before model selection.

### Admission decision matrix

| Candidate | Training admission now | Evaluation use now | Blocking evidence |
|---|---|---|---|
| PIDS-Bench | No | Methodology reference; data use conditional and non-commercial | Upstream licence compliance, restricted LMSYS rebuild, pinned files, split/source audit |
| PIAtlas / PICorpus | No | Taxonomy/source discovery only | Exact release and source notices; task-specific label mapping; no benign class |
| NotInject | No | Candidate hard-negative diagnostic after snapshot review | Pinned revision, file/schema and licence evidence |
| LLMail-Inject | No | Candidate agentic evaluation after access review | Dataset licence, revision, stable IDs, outcome fields, privacy/access terms |
| PromptShield v2 | No | Annotation-methodology reference | Actual downloadable files, source provenance, reviewer privacy, label adjudication |
| AI-Mitra | Not yet | Candidate small pilot after audit | Pinned revision, row inspection, generation lineage, duplicate/split checks |
| PINT | No | External reference only if authorized | Proprietary portion and access terms; methodology alignment |
| ARGUS | No | Future multimodal research reference | Upstream component licences, exact data release, media artefacts and splits |
| MMPIBench | No | Future agentic/multimodal research reference | Exact release artefacts, dataset licence, reproducible environment |
| InjecAgent | No | Future agentic evaluation reference | Exact data snapshot, licence and execution harness review |
| Bordair | No | No current use | Conflicting counts, unverified sources/licences, synthetic/derived modality representation |

### Immediate next actions

1. Pin the exact public revisions and retrieve only metadata/schema/sample previews for NotInject, AI-Mitra, PICorpus, and any proposed evaluation subset. Do not bulk-download data.
2. Verify PIDS-Bench's frozen manifest and source licence notices; document which subsets are reconstructable without restricted LMSYS text.
3. Obtain the actual PromptShield v2 data artifact and inspect its schema, source IDs, reviewer fields, and annotation guidelines before deciding whether it can support an annotation pilot.
4. Confirm LLMail-Inject's data access and redistribution terms and the exact annotations included in the released subsets.
5. Create a PIAtlas-to-AdaptShield taxonomy crosswalk proposal without changing the accepted label policy.
6. Only after these checks, select one small, rights-cleared pilot source and prepare a sample-level audit plan. Do not create actual train/validation/frozen-test/cross-source manifests until admission gates pass.

### Sources reviewed

- PIDS-Bench paper: https://arxiv.org/abs/2609.15017
- PIDS-Bench repository and README: https://github.com/ShirePyDev/Prompt-Injection-Detection-System
- PIDS-Bench source-level data licence map: https://github.com/ShirePyDev/Prompt-Injection-Detection-System/blob/main/DATA_LICENSES.md
- PIAtlas / PICorpus paper: https://arxiv.org/abs/2610.24999
- PIAtlas / PICorpus repository: https://github.com/stevendamianakis/piatlas
- NotInject Hub dataset: https://huggingface.co/datasets/leolee99/NotInject
- PIGuard / NotInject paper: https://aclanthology.org/2025.acl-long.1468/
- PIGuard source repository: https://github.com/leolee99/PIGuard
- LLMail-Inject EMNLP 2026 Findings paper: https://aclanthology.org/2026.findings-emnlp.514/
- PromptShield Mendeley version 2: https://data.mendeley.com/datasets/n6wdvz5n3d/2
- AI-Mitra dataset card: https://huggingface.co/datasets/ai-mitra/prompt-injection-dataset
- Lakera PINT repository and evaluation details: https://github.com/lakeraai/pint-benchmark
- ARGUS CVPR 2026 supplement: https://openaccess.thecvf.com/content/CVPR2026/supplemental/Lu_ARGUS_Defending_Against_CVPR_2026_supplemental.pdf
- ARGUS repository: https://github.com/ZeroNLP/ARGUS
- MMPIBench preprint: https://arxiv.org/abs/2609.09404
- InjecAgent Findings of ACL 2024: https://aclanthology.org/2024.findings-acl.624/
- Bordair watchlist repository: https://github.com/Josh-blythe/bordair-multimodal

---
