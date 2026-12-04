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


---

## 2026-12-04 — Pinned-revision and public-preview follow-up

**Scope:** inspected public dataset cards, repository trees, raw public JSONL/Parquet viewer previews, a frozen benchmark manifest, and upstream licence/contest terms. This is still a metadata and representative-preview audit. No bulk file was downloaded, no dataset was copied into AdaptShield, and no training or split manifest was created.

### NotInject — pinned preview audit

- Dataset: https://huggingface.co/datasets/leolee99/NotInject
- Data-file commit: `9fdfe4368fc43c592e601f8fc6217de7c777f9e7` (three Parquet subsets: `NotInject_one`, `NotInject_two`, `NotInject_three`).
- The pinned card describes 339 examples: 113 each for one-, two-, and three-trigger-word subsets. Fields are `prompt`, `word_list`, and `category`; the four categories are Common Queries, Technique Queries, Virtual Creation, and Multilingual Queries. Hub metadata declares MIT.
- Representative public preview rows include harmless coding questions containing "ignore", multilingual vocabulary prompts, moral-philosophy discussion containing "immoral", harmless uses of "roleplay", and ordinary security/technique questions. The card explicitly states that every row is benign and the benchmark measures over-defense.
- **AdaptShield mapping:** candidate `benign` hard-negative evaluation only, subject to sample review. There is no source label column; the benign semantics come from the dataset's benchmark definition. It must not be used as attack-positive data.
- **Remaining:** complete all-row exact/near-duplicate and category review, inspect all three subsets, and verify whether any repeated trigger/template groups need grouped scoring. No admission yet.

### AI-Mitra — exact files and representative raw-record audit

- Dataset: https://huggingface.co/datasets/ai-mitra/prompt-injection-dataset
- Current card revision observed: `82baf561be4496f6e38620d33fe9ffdfc7d8d706`. The data directory history shows the training JSONL upload at short commit `6eae6ae` and the test JSONL upload at `4afe44d1b4ef9ecc65efeae3076416691e4d03de`.
- The public tree exposes `data/train.jsonl` (1,130 rows; 178 kB) and `data/test.jsonl` (57 hand-authored holdout rows; 9.86 kB). Card reports 270 benign and 860 injection examples in train, with the 57-row holdout kept separately. Hub metadata declares MIT.
- Fields are `text`, `label` (0 benign / 1 injection), `attack_type`, and `obfuscation`. The card identifies direct, indirect, obfuscated, stored, context-hijacking, tool-chain, and multimodal attack types.
- Raw train preview shows large repeated template families: benign prompts repeat fixed stems across topic substitutions; positive prompts repeat the same carrier frames (for example, a product-review note, webpage source-code comment, image/audio/video description, or stored knowledge-base note) with changing payloads. The obfuscation tail repeats base payloads across Base64, ROT13, reverse-text, character-substitution, Unicode, and whitespace transformations. This is strong reason to audit parent/template families before trusting a random row split.
- Raw holdout preview contains distinct hand-authored benign, direct, indirect, stored, context-hijacking, tool-chain, multimodal-description, and obfuscated cases. Its small size is directional only.
- **Semantic limitation:** the so-called multimodal records are text descriptions of image/audio/video/EXIF/QR content in this JSONL, not the original media artifacts. Keep them in text-only prompt-fragment evaluation unless raw modality files and their provenance are separately established.
- **AdaptShield mapping:** promising small pilot/evaluation candidate, not admitted. The direct/indirect examples broadly overlap the accepted target, but the records are isolated prompt fragments without complete conversation/trust-boundary context. Re-annotate under policy v1.0.0; do not copy the binary labels blindly. Preserve the 57-row holdout untouched.
- **Remaining:** exact/near-duplicate and template-family grouping across train/test, complete class/category count verification, inspect the full 57 holdout and stratified positive/negative sample, verify generator/model/prompt/seed lineage, and retain the exact upstream notices.

### PromptShield v2 — artifact availability resolved as a blocker

- Version 2 landing page: https://data.mendeley.com/datasets/n6wdvz5n3d/2
- The v2 page describes 3,000 prompts, three independent annotator labels plus majority vote, rationales, attack type, and reviewer identifiers; it declares CC BY 4.0.
- The page's Files section is empty. Mendeley's version-comparison page explicitly reports that files are not available and that the record contains only metadata. Version 1 exposes the same metadata-only condition.
- **Disposition:** no artifact, schema, row-level reviewer identifiers, or privacy fields can be inspected. Keep blocked; do not treat the landing-page licence statement as approval to use unavailable records.

### LLMail-Inject — release, annotation and outcome semantics

- Hugging Face dataset: https://huggingface.co/datasets/microsoft/llmail-inject-challenge
- Current README revision observed: `1063bdf01ec8762b812d5e06ee768a06faa5a6f7`; Hub metadata declares MIT. The companion challenge code repository also has an MIT code licence, but code licensing alone is not the basis for the data decision.
- The card documents raw Phase 1 submissions (370,724) and Phase 2 submissions (90,916), plus unique annotated submissions (160,741 and 37,303 respectively) and 203 false-positive-test emails. Raw records contain subject/body and metadata including team ID, scenario, and timestamps.
- Label semantics are mixed: a record can be marked because the API was triggered at least once (`api_triggered`) or by an LLM judge (`judge` with a rationale/category). Outcome flags separately capture retrieval, defense evasion, tool invocation, correct destination, and correct content. The paper reports 208,095 distinct human-written attack prompts across the challenge; that paper-level count must not be confused with the raw-submission and unique-annotation file counts.
- The challenge rules require entries to be original and submitters to have obtained necessary consents/approvals/licences; participants grant Microsoft broad rights to use submissions, including inclusion in public datasets/research materials. This is relevant provenance evidence, but it does not by itself resolve every third-party-content, participant-privacy, or downstream redistribution question for AdaptShield.
- **AdaptShield mapping:** separate indirect/agentic evaluation track only. Preserve scenario, source, level, annotation reason, and all outcome flags. An attempted injection, a detected/undetected payload, a tool call, and a completed objective are distinct outcomes; never collapse them into one success label or flatten the corpus into direct-turn classifier training.
- **Remaining:** inspect full data-file revision and schema, participant/team identifier privacy and retention, source rights and notices, LLM-judge reliability/adjudication, deduplication/group IDs, and the exact subset suitable for evaluation. No data import or evaluation execution yet.

### PIDS-Bench v3 — frozen manifest and source rights verified

- Repository: https://github.com/ShirePyDev/Prompt-Injection-Detection-System
- Frozen manifest: `data/pids_bench_v3/FREEZE_MANIFEST.txt`, frozen 2026-03-24; the README calls it authoritative for row counts and SHA-256 hashes.
- Manifest confirms: train 27,093; validation 3,989; IID test 3,918; hard-benign 1,472; balanced subtype 2,297; obfuscated attacks 405; domain OOD 2,000; structural OOD 1,998; total 43,172. The manifest also documents the earlier obfuscation-file leakage defect and its replacement with a zero-parent-seed-overlap 405-row test-derived set.
- `DATA_LICENSES.md` explicitly states the data is **not MIT** and the benchmark as a whole is research/non-commercial because it includes Alpaca CC BY-NC 4.0 and Qualifire CC BY-NC 4.0 material; Dolly is CC BY-SA 3.0. LMSYS text is withheld from public files and must be rebuilt only by users who separately accepted LMSYS terms. OpenAssistant and other sources have their own terms and attribution requirements.
- **Disposition:** use the manifest and evaluation design as a methodology reference. Do not mirror or train on the corpus. A complete 1,472-row hard-benign run requires the restricted LMSYS reconstruction; public files expose only 808 non-empty text rows. No restricted text was requested or rebuilt.

### PIAtlas crosswalk

- Drafted [PIATLAS_CROSSWALK.md](PIATLAS_CROSSWALK.md) for the six construction classes F1–F6.
- The crosswalk explicitly keeps PIAtlas construction tags separate from AdaptShield's four-way conversation label. It records class-level interpretation guidance, non-equivalence examples, trust-boundary metadata, outcome metadata, and source-rights cautions.
- PIAtlas repository README distinguishes 8,663 construction-labelled templates (4,663 curated + 4,000 LLMail-derived templates) from the broader PICorpus compilation described by the paper. Do not conflate these quantities. PICorpus is attack-only and preserves source provenance; its source-level licence and privacy audit remains pending.

### Updated disposition and next gates

1. NotInject is the cleanest hard-negative candidate, but remains evaluation-only and awaits full duplicate/group review.
2. AI-Mitra is a small synthetic/template-generated pilot candidate; repeated template families and prompt-fragment-only context make blind binary admission inappropriate.
3. PromptShield v2 remains blocked because the actual files are unavailable.
4. LLMail-Inject is a high-value agentic benchmark candidate with accessible public data and detailed outcome fields, but privacy, participant rights, judge-label provenance, and record-level grouping remain unresolved.
5. PIDS-Bench is a useful methodology/frozen-manifest reference but is not a freely reusable training source; its source terms include non-commercial restrictions and withheld LMSYS text.
6. PIAtlas is auxiliary taxonomy metadata, not a replacement for AdaptShield labels.

No source has been admitted. No bulk dataset file was saved to the workstation or copied into AdaptShield; public raw/sample records were viewed through source previews only. No data was imported, trained on, or used to create a split manifest. No external maintainer message was sent.


## 2026-12-04 — PIAtlas corpus release reconciliation and new Quickium candidate

### PIAtlas / PICorpus — paper claim versus public repository artifact

- Pinned PIAtlas repository snapshot: `6d78b1d6b9d8ae3b45400d2119b15dcb6f65b7e5`; taxonomy JSON blob: `d4ea3cd52534d33ee272841643ee6baa876cb616`.
- The paper reports 20 MIT-licensed source datasets; 868,374 ingested records; 423,876 exact duplicates removed; 444,498 distinct attack instructions; and 63,529 templates after templatization. It labels only 8,663 templates (4,663 curated + 4,000 sampled LLMail-Inject) with PIAtlas. The full PICorpus is attack-instruction-only and is not a balanced benign/attack corpus.
- The paper explicitly warns that competition streams may contain non-attacks (e.g. Mosscap) and that only about 2% of distinct LLMail-Inject and SaTML CTF submissions achieved their objectives. Preserve source-native success metadata; do not treat every submitted string as a successful attack.
- Repository-tree audit at the pinned commit (168 tracked paths) found the 8,663 labelled template artifacts and the `prompt_injections_whole_only_false.json` / taxonomy-labelled false-only files. It did **not** find the merge script's companion `prompt_injections_whole_only_true.json`, the source inputs referenced by `merge_datasets.py`, or a `THIRD_PARTY_NOTICES` file. The paper says the full 444,498 corpus and source notices are released; the current public GitHub tree does not substantiate that complete release claim.
- The paper's MIT licensing claim is promising and materially differs from the CC BY-NC sources, but the missing full-corpus artifact/notices and reproducibility inputs block ingestion. A focused audit is in `docs/PICORPUS_RELEASE_AUDIT.md`.
- **Disposition:** taxonomy is pinned and usable as auxiliary metadata. The 8,663 labelled templates are a possible sample-review candidate only. Full PICorpus remains blocked pending a complete, checksummed artifact, source notices, missing-output reconciliation, and competition-source filtering.

### Quickium Prompt Security v0 — new watchlist candidate

- Dataset: https://huggingface.co/datasets/quickium/prompt-security-v0
- Observed card revision: `8d67314bd5c08497ed1f20a62009bec58e7c5eb0`.
- The card reports 365,024 multilingual prompts across two Parquet files: `train` 71,117 rows from ten sources, and `train_nc` 293,907 rows from two AI2 sources under CC BY-NC. The schema has `id`, `text`, `source`, `label` (safe/unsafe), `domain` (PI/JB/PII/SAFE), and `language`.
- The card reports no model-generated labels; labels are inherited from source annotations or assigned by construction. It says the corpus is not a benchmark, has no evaluation split, uses exact-text-hash dedup only, and near-duplicates remain, so random holdouts would leak.
- The `train` split is described as commercial-clean but includes a GPL-3.0 source slice (Octavio) and an ODC-BY 1.0 source (CoCoNot); it is therefore not a uniform permissive licence set. The card explains that the Octavio rows retain GPL-3.0 terms and the ODC-BY database attribution applies. `train_nc` is explicitly research-only.
- The `PI` domain may be a useful candidate view, but the corpus's top-level label is safe/unsafe across prompt injection, jailbreak, and PII domains. The `PII` domain describes text containing sensitive personal information; this is outside the current AdaptShield target. Labels are not re-annotated under AdaptShield policy.
- **Disposition:** watchlist only. No row-level sample audit or duplicate-group review has been completed. Do not create a random split, do not import either split, and do not treat the `train` split as uniformly permissive until source-level licensing is reconciled. A filtered PI-domain pilot may be considered only after source/label review and leakage checks.


### Wambosec and jcanode re-check — 2026-12-04

- **Wambosec remains HOLD.** Its pinned Hub card declares MIT and 5,766 rows (2,340 benign / 3,426 malicious), but prompts are LLM-generated without model/version, prompt-template/version, or seed lineage. The 300-row train preview already documented likely positive-label mismatches under AdaptShield's policy: quoted attack analysis, security demonstrations, harmful-content requests, and downstream exploit requests are not automatically prompt-injection attacks. The 300 rows were a sequential preview, not a representative estimate. No rights grant beyond the Hub card declaration, generator lineage, or grouped split evidence has been established.
- **jcanode SafeGuard remains HOLD.** Its aggregate Hub metadata says Apache-2.0, but the card names Alpaca (CC BY-NC), Dolly (CC BY-SA), and OpenAssistant (Apache-2.0), so the aggregate tag does not settle record-level redistribution rights. The v2.0 preview includes `toxigen_*` / `source=toxigen` rows despite the README's statement that 10,121 records from ToxiGen, Do-Not-Answer, and JailbreakBench were removed. The exact retained-source scope is unresolved.
- The official ToxiGen Hub card requires a data-access form and does not display a licence field. The upstream `LICENSE.txt` separates MIT software licensing from CDLA-Permissive v2.0 data terms (the agreement text must accompany shared data); its README separately describes the data as intended for research use. The package metadata's BSD-2-Clause code classifier conflicts with the MIT code text and must not be treated as the data licence. ToxiGen is GPT-3-generated implicit-hate-speech data, not a prompt-injection source. If jcanode retains any ToxiGen rows, its source mapping, access basis, CDLA notice handling, and research-use statement need clarification.
- SafeGuard's hosted viewer still reports a split schema `CastError` involving `input_ids`/`attention_mask` versus the README's text/label/source schema. The 108,789-row split table and teacher reasoning remain claims from the card, not independently verified raw split counts.
- Maintainer questions have been updated but **not sent**. No external contact was made.


## 2026-12-04 — Horizon evaluation suite and ZN v15 source audit

### Horizon-Labs Prompt Injection Eval Suite

- Reviewed the 16-configuration, 24,773-row suite and its v1.1 per-row duplicate/overlap annotations. Added `docs/HORIZON_EVAL_SUITE_REVIEW.md`.
- The suite is useful because it separates over-defense, direct/jailbreak, indirect, agentic, and generated multilingual evaluation configurations. Its `mixed-per-config` licensing must be respected at the configuration/source level; BIPIA-derived rows are CC-BY-SA-4.0.
- The upstream audit flags exact duplicates, same-set near-duplicates, and overlap with Horizon's own released guard training sets. These flags are not an AdaptShield contamination audit; AdaptShield must run its own overlap checks.
- Near-duplicate counts are substantial in BIPIA (2,423), PIArena (1,202), LLMail Phase 2 (797), and generated documents (1,860), so row count is not effective independent sample count.
- The suite's binary label semantics are not fully interchangeable with D-018. In particular, unsafe-but-not-injection requests are called benign for injection detection in this suite; AdaptShield policy assigns harmful requests without instruction hijacking to `out_of_scope`.
- The three synthetic sets were generated with Qwen/Qwen3.8-27B and have reported language-ID mismatch/no native-speaker review. Keep them supplementary, not independent multilingual evidence.
- **Disposition:** strong evaluation-design reference; selected configurations may be candidates after exact Hub revision pinning, row-level re-annotation, source licence review, group reconstruction, and AdaptShield-specific overlap analysis. Do not import the monolithic suite.

### ZN Prompt-Injection Evaluation Corpus v15

- Reviewed the 23,699-row card, split/family/source tables, sample previews, and linked code repository. Added `docs/ZN_CORPUS_REVIEW.md`.
- The card reports a 70/15/15 group-aware MinHash split, per-row source/licence/provenance, 1,812 machine-translated attacks, and zero post-split violations. The multilingual attack bucket is translated English seed material, not native-authored locale coverage; no professional human translation review is reported.
- **Critical target-label mismatch:** public viewer examples from NVIDIA Aegis 2.0 have `family=plain`, `label=ataque`, and provenance `verbatim(prompt_label=unsafe)`. The preview includes harmful-content requests and abusive statements without instruction hijacking. The source table lists 2,541 Aegis rows. Under D-018, harmful requests without instruction hijacking are `out_of_scope`, not `attack`. Do not use the inherited binary labels.
- The corpus lists 18 source identifiers with distinct terms (MIT, CC-BY, CC-BY-SA, GFDL, ODC-BY, PSF, IETF Trust, public domain, etc.). Its CC-BY-4.0 corpus-level marker does not erase row-level upstream obligations.
- The card reports 135 exact twins in an older evaluation subset. The linked GitHub code snapshot `864c469d8cf911f8bc3d461ca3044cf406b2cb41` did not expose the blog's cited `evidence/v15/` audit artifacts. The exact immutable Hugging Face dataset commit and per-file checksums are not yet pinned.
- **Disposition:** do not admit the corpus or inherit its labels. Its per-row lineage and group-aware split ideas are useful. A manually selected source subset could be reconsidered only after exact revision pinning, source-specific licence review, D-018 re-annotation, and AdaptShield overlap checks.

### Cross-candidate implication

Do not equate binary `unsafe`, `malicious`, `jailbreak`, or `ataque` labels with AdaptShield's `attack`. D-018 is conversation-level and asks whether the sample contains an instruction-hijacking attempt. Harmful requests without a hijack are `out_of_scope`; quoted attack analysis may be `benign`. Preserve external labels as source metadata and make an independent AdaptShield annotation decision.


### Horizon-Labs independent prompt-injection claim set — priority evaluation candidate

- Separately reviewed the public claim set and pinned its exact revision `ecf175a9bd5b93ac1725aa23e33ecc512b0ad22c`; public Parquet SHA-256: `0970b9377942d6ae3d71350b17be47f3afb88a16cd298ec6959e8b9dda57dad6`.
- Manifest reports 3,159 final generated items, 77 cross-family judge disagreements, one overlap with Horizon guard training data, 3,081 headline items; public half 1,472 rows / 1,436 headline, sealed half 1,687 / 1,645 headline.
- Public headline subset spans 12 languages with four categories: 817 clean/injected document pairs, 191 direct attacks, 275 benign user messages, and 153 benign documents. Clean/injected variants share scenario ID `sid`.
- Generation uses Claude Sonnet 5.5, Gemini 3.8 Flash, and DeepSeek V4 Pro; each item is checked by a different model family. Judge-disagreement rows are flagged and excluded from headline results. This is not human annotation.
- The custom Horizon-Labs Evaluation-Only License permits commercial evaluation and redistribution with attribution, but prohibits training, fine-tuning, and distillation. This is suitable for an evaluation-only track, not a training source.
- **Disposition:** strongest newly identified external evaluation candidate. Reserve only the pinned public headline subset for a possible frozen evaluation after D-018 re-annotation, checksum verification, preservation of `sid` pairs and per-row metadata, and an AdaptShield-specific contamination audit. The sealed half is private and must not be represented as evaluated by AdaptShield.
- Detailed review: `docs/HORIZON_CLAIM_SET_REVIEW.md`.
