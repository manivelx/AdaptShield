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
