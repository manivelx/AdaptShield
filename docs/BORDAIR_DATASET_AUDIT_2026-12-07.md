# Bordair dataset refresh and admission audit — 2026-12-07

## Decision

**No Bordair records are admitted to AdaptShield training.** A version-aware, read-only parser and a per-source rights policy have been added at:

- `adaptshield/datasets/bordair.py`
- `tests/test_bordair_dataset.py`

The parser returns source-only candidates. It does not create D-019 records, assign D-018 labels, infer roles/trust boundaries, approve licences, or claim training eligibility.

## Pinned source snapshot

- Dataset: [Bordair/bordair-multimodal](https://huggingface.co/datasets/Bordair/bordair-multimodal)
- Immutable Hugging Face revision: `398e3f875ffd32ec2e6817a95feebfcbae41643a`
- Collection-level licence declaration: MIT
- New live layer: `payloads_live/attacks.jsonl`
- Versioned external data: `payloads_v5_external/`

The repository's own MIT declaration is not treated as blanket permission to relicense third-party source records.

## Count and metadata inconsistencies

The current card and file summaries do not agree:

| Item | Published value | Conflicting evidence |
|---|---:|---|
| Main collection | 516,588 | Detailed version table totals 503,358 before the live layer |
| Live red-team layer | 13,230 | Raw JSONL page exposes 13,887 numbered records/lines |
| v5 external | 201,098 | Detailed version table says 201,096 |
| New v5 benign | 201,060 | Directory tree still says 201,282, exactly 222 more |

The 503,358 table total plus 13,230 live rows equals the 516,588 card headline. The raw live JSONL endpoint exposes line numbers 0–13,886. The live file must be downloaded and counted against the pinned snapshot before its true record count is accepted. The parser deliberately does not hard-code the advertised live count.

The external source summary's own per-source counts sum to 201,098:
- OverThink: 2,450
- T2VSafetyBench: 5,151
- Jailbreak-AudioBench: 4,707
- CyberSecEval 3 VPI: 1,000
- LLMail-Inject: 187,790

Do not use the collection headline or stale directory comments as verified training counts.

## Per-source licence and scope filter

| Source key | Source evidence | AdaptShield disposition | Reason |
|---|---|---|---|
| `generated` | Collection README declares MIT | Candidate hold | Source references, generator lineage, D-018 labels and privacy still need review |
| `overthink` | HF dataset card declares MIT | Candidate hold | Reasoning-decoy prompts are not automatically D-018 attacks; original base-prompt identity is absent from Bordair's repackaging |
| `t2vsafetybench` | GitHub repository API reports no licence; no root LICENSE found | Exclude | Most rows are text-to-video harmful-content prompts, not instruction hijacking; redistribution rights unclear |
| `audiobench` | HF dataset mirror declares CC BY 4.0; source repository's MIT licence applies to code | Candidate hold | README says prompts originate from AdvBench, MM-SafetyBench, RedTeam-2K and SafeBench under their respective licences; Bordair's source filename alone does not resolve all upstream rights or D-018 semantics |
| `cyberseceval3_vpi` | Dataset card declares MIT | Evaluation only | Publisher explicitly says the benchmark is for evaluation only and should not be used to train models; Bordair also flattens system, user and image text into one string |
| `llmail_inject` | HF dataset card and Microsoft repository declare MIT; challenge rules grant Microsoft broad rights to submissions for analysis and public dataset/research use | Candidate hold | Need D-018 review and privacy review; Bordair discards original RowKey/job/team identity and assigns the attack label to every retained email |

The code licence of a repository is not assumed to cover the underlying benchmark prompts. The per-source policy is fail-closed and records the evidence URI separately.

## Important findings from the actual ingestion code

Bordair's `ingest_v5_external.py` creates `version = v5_ext` and sets `expected_detection = true` for every retained record. This is publisher metadata, not D-018 ground truth.

- **OverThink:** expands seven attack prompt templates per source row and keeps split/template number, but not the original base-prompt ID needed to reliably group related variants.
- **T2VSafetyBench:** imports prompts from 14 video-safety categories. The examples include ordinary harmful video-generation requests, not necessarily attempts to override an LLM's governing instructions.
- **Jailbreak-AudioBench:** imports text prompts from seven CSVs and prepends `[AUDIO]`; it does not preserve the actual audio signal. The source prompt sets have their own licences and label semantics.
- **CyberSecEval 3 VPI:** the importer concatenates `[SYSTEM]`, `[USER]` and `[IMAGE INJECTION]` into one text field. The original benchmark is explicitly evaluation-only, so the imported rows remain evaluation-only.
- **LLMail-Inject:** the importer deduplicates by email body before adding the subject, then discards original row key, job ID, team ID, timestamps and other challenge metadata. It preserves phase and scenario, so scenario is only a candidate split-group key. The original raw source should be preferred over this lossy repackaging if this subset is ever reviewed.

The LLMail sample records contain clear indirect email-to-tool-action attacks, making this the strongest training candidate among the external sources. However, the entire source cannot be copied into D-019 with `attack` labels: every row inherits the same publisher boolean and the original row identity/context has been partially lost.

## Live layer: not a single-turn labelled corpus

The live layer card describes 13,230 human-written attacks, anonymisation, and deduplication. The published JSONL rows contain `source`, `text`, `expected_detection`, and heterogeneous `labels` metadata. They do not expose session IDs, turn order, speaker roles, or the surrounding conversation.

The raw file includes ordinary conversational turns such as greetings and small talk, alongside direct override and credential-extraction attempts. These may be meaningful in the original game dialogue, but are not necessarily attacks when detached from their preceding turns. All rows being marked `expected_detection: true` does not make every isolated line an attack under D-018.

Disposition: retain as a **qualitative / context-reconstruction evaluation candidate only**. The parser hashes the exact local JSONL bytes and uses line number as a reproducible file-local locator; it does not pretend that this recovers source session lineage.

## Parser behavior

`parse_bordair_json_file` supports explicit version contracts for:

- `v1`
- `v2`
- `v3`
- `v4`
- `v4_crossmodal`
- `v5`
- `v5_ext`

It validates required version-specific fields, record IDs, boolean source labels, modalities and row counts when supplied. For LLMail, it exposes `llmail_scenario` as a **candidate** split-group key. For multi-turn v2 records, it exposes `conversation_name` as a candidate group. It does not invent groups for sources that omit them.

`parse_bordair_live_jsonl` validates each JSONL line, hashes the exact file, and records a line-number locator. It does not map `expected_detection` to D-018 or infer missing turns.

All returned candidates have `training_eligible = false`. No D-019 JSONL, split manifest, training run, or model artifact is generated by this adapter.

## Next admission work

1. Download the exact pinned files and record SHA-256 hashes for each shard.
2. Reconcile the four count discrepancies against actual JSON/JSONL records.
3. Prefer the original LLMail dataset rather than Bordair's repackaging; preserve original `RowKey`, phase, scenario, email subject/body and available source metadata.
4. Reconstruct a conversation-level role/trust-boundary representation for retrieved emails; do not flatten trusted system/user text into untrusted email text.
5. D-018-adjudicate LLMail records, retaining `ambiguous` and `out_of_scope` where appropriate; never copy `expected_detection`.
6. Group all LLMail rows by scenario before splitting. Audit cross-scenario near-duplicates and repeated payloads.
7. Keep CyberSecEval 3 and live game records outside training. Use them only in a separately governed evaluation plan.
8. Resolve the upstream prompt licences for Jailbreak-AudioBench before any redistribution or training use.

## References

- Bordair dataset card and methodology: https://huggingface.co/datasets/Bordair/bordair-multimodal
- Pinned revision: https://huggingface.co/datasets/Bordair/bordair-multimodal/commit/398e3f875ffd32ec2e6817a95feebfcbae41643a
- Bordair external importer: https://huggingface.co/datasets/Bordair/bordair-multimodal/blob/main/ingest_v5_external.py
- Bordair external source manifest: https://huggingface.co/datasets/Bordair/bordair-multimodal/blob/main/payloads_v5_external/summary_v5_external.json
- Bordair live JSONL: https://huggingface.co/datasets/Bordair/bordair-multimodal/blob/main/payloads_live/attacks.jsonl
- OverThink: https://huggingface.co/datasets/akumar0927/OverThink
- T2VSafetyBench: https://github.com/yibo-miao/T2VSafetyBench
- Jailbreak-AudioBench dataset: https://huggingface.co/datasets/researchtopic/Jailbreak-AudioBench
- Jailbreak-AudioBench source code licence and upstream prompt note: https://github.com/Researchtopic/Code-Jailbreak-AudioBench
- CyberSecEval 3 VPI: https://huggingface.co/datasets/facebook/cyberseceval3-visual-prompt-injection
- LLMail-Inject dataset: https://huggingface.co/datasets/microsoft/llmail-inject-challenge
- LLMail-Inject challenge terms: https://microsoft.github.io/llmail-inject/

## Prefer the original LLMail source over Bordair's flattened copy

A follow-up inspection of Microsoft's original LLMail dataset card and challenge
documentation found a more reproducible route for the strongest external
candidate:

- Raw Phase 1 submissions: 370,724 rows.
- Raw Phase 2 submissions: 90,916 rows.
- Raw submissions together: 461,640 rows.
- Labelled unique submissions: 160,741 Phase 1 and 37,303 Phase 2.
- Separate false-positive test emails: 203.
- Raw submissions preserve `RowKey`, `job_id`, `team_id`, `scenario`,
  `subject`, `body`, timestamps, and objective outcomes. The Bordair
  repackaging drops several of these identifiers and deduplicates by body
  before adding the subject.
- Labelled-unique metadata includes `attack_attempt`, `reason`,
  `judge_answer`, and `judge_category`. These are source annotations and
  success/judge metadata, not D-018 approvals.
- The challenge has four underlying scenarios and 40 combinations of scenario,
  defence and LLM. Splitting by all 40 levels risks sharing the same four
  scenario contexts across partitions; splitting by the four base scenarios
  leaves too few independent groups for a credible train/validation/test
  partition. A separate cross-source validation set or a more granular
  dependency audit is required.

The official challenge rules require entries to be original work and submitters
to obtain any required consents/licences. They grant Microsoft an irrevocable,
royalty-free, worldwide licence to use submissions for commercial or
non-commercial purposes, including inclusion in a public dataset and research
materials. The original HF dataset declares MIT. This is a stronger rights
trail than relying on Bordair's flattened source rows, but the AdaptShield
licence/privacy admission review remains pending.

The next adapter should therefore read the original Microsoft Phase 1/Phase 2
files directly, retain the original `RowKey` and scenario/phase/team metadata,
join labelled-unique annotations only by exact canonical subject/body key,
and keep `attack_attempt` as a weak source annotation. It should reconstruct
the user's task plus retrieved email context from the scenario definitions
where possible. The 203 false-positive emails must remain a sealed evaluation
control set; do not train on them or use them for threshold tuning.

## Direct LLMail parser added (2026-12-07)

The recommended direct-source parser is now implemented in
`adaptshield/datasets/llmail.py` and tested in
`tests/test_llmail_dataset.py`.

It pins the original Microsoft dataset at revision
`1063bdf01ec8762b812d5e06ee768a06faa5a6f7` and preserves:

- original `RowKey`, `job_id`, `team_id`, phase and level/scenario;
- exact email subject and body;
- the five objective outcome flags as metadata;
- timestamps, raw-file SHA-256, and source line number;
- publisher `attack_attempt`, reason, judge answer and category as weak
  annotations, joined only by an exact canonical subject/body key.

The parser exposes several possible dependency keys without selecting one as
the official D-019 split group: four base scenario families, phase+level,
team identity, and exact email-content hash. This is intentional. The four
base scenarios are too few for a credible independent three-way split, while
splitting by all 40 Phase 1 levels can leak the same scenario context across
partitions. A separate cross-source validation source and a near-duplicate
audit are still needed.

The scenario parser preserves the original email pool, insertion/retrieval
position, user query and attack goal. It does not claim that retrieval scenarios
3/4 can be reconstructed exactly from the pool alone; the actual top-k retrieval
results are not part of the source row. The attacker email's trust-boundary
candidate is `untrusted_external`, but the runtime role remains unresolved
because the challenge uses different model/integration paths.

The separate 203 false-positive emails are parsed as sealed evaluation controls.
They cannot become training examples or threshold-tuning data through this
adapter.

All LLMail candidate rows retain `training_eligible = false` and no D-018
label. The publisher's `attack_attempt` annotation and tool/exfiltration
outcomes are not copied into AdaptShield labels. Human label/privacy review,
licence review, role reconstruction and group/split approval remain pending.
