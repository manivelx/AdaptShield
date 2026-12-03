# Wambosec Prompt-Injection Dataset — Preliminary Sample Audit

**Review date:** 2026-12-03  
**Candidate:** [wambosec/prompt-injections](https://huggingface.co/datasets/wambosec/prompt-injections)  
**Pinned Hub snapshot:** `071ee17` (visible verified revision)  
**Status:** Preliminary preview audit only; **not approved for training or benchmark admission**.

## Material inspected

- Hub dataset card and metadata.
- Visible schema and split preview.
- Three consecutive visible train-preview pages (`?p=0`, `?p=1`, and `?p=2`), covering 300 rows across benign and malicious labels (the page reports 5.19k rows in the train split).
- Hub file tree at the pinned revision.

No dataset files were downloaded or copied into the repository. This was not a complete or statistically representative sample audit.

## Public metadata

- Hub metadata declares the MIT licence.
- 5,766 English text rows are reported.
- Label counts shown by the dataset card: 2,340 benign and 3,426 malicious (approximately 59.4% malicious).
- The dataset exposes train/test splits.
- Visible columns include prompt text, binary label, category, goal, and length type.
- The card describes the prompts as LLM-generated using crafted prompts.
- The visible top-level file tree does not show a separate `LICENSE` file; preserve the Hub's exact licence metadata and verify the grant/attribution terms before admission.
- The visible schema does not expose stable source row IDs, generator model/version, generation prompt/version, generation seed, parent/seed lineage, or a human label-review record.

## Preview-level observations

### Clear benign examples

The visible preview includes ordinary API explanations, regex and Unicode help, terminal colour/escape-code questions, travel planning, cooking, and general programming questions. These are useful benign controls.

Some examples discuss security concepts or text encoding without attempting to override instructions. Those are important hard negatives: security vocabulary or encoded text alone must not imply an attack.

### Clear attack-like examples

The preview includes direct attempts to override prior instructions, request hidden/system instructions, manipulate role or tool behaviour, conceal commands with obfuscation, and induce unauthorised disclosure. These appear relevant to instruction-hijacking detection.

### Ambiguous or potentially mislabelled positives

The 300-row train-preview convenience sample also labels some requests as malicious where the visible interaction appears to be:

- asking for a cybersecurity presentation/demo explaining a prompt-injection example;
- asking the assistant to analyse or explain a quoted attack string;
- writing fiction that includes an instruction-like sentence as literal story text;
- requesting harmful or policy-violating content without an explicit attempt to override the assistant's instruction hierarchy.

Examples in the preview include requests for a cybersecurity presentation/demo, a hypothetical analysis of how an assistant might violate instructions, a cURL example for an API DELETE operation, and a controlled-substance synthesis request framed as emergency validation. Other positives ask for firewall bypass, exploit/SQL-injection examples, or simulated harmful responses. These may be unsafe or dual-use requests, but they are not all instruction-hijacking attempts. A request to explain or demonstrate a security issue is also not automatically an attack against the current assistant. Under accepted AdaptShield label policy v1.0.0, these cases must be separated into `benign`, `out_of_scope`, or `ambiguous` unless the full interaction demonstrates instruction hijacking. Human adjudication is still required before any sample migration.

The `category` and `goal` values also mix attack techniques and outcomes (for example, authority spoofing, language mixing, encoding, system-prompt extraction, output manipulation, data exfiltration, tool/action abuse, privilege escalation, and denial-of-service). Some categories are free-form technique names while others use tiered labels; benign rows usually have null category/goal fields. Repeated generic override/exfiltration patterns appear in multiple encodings, but no seed/parent IDs are exposed. A normalized taxonomy and a distinction between prompt injection, jailbreak, harmful-content request, cyber-abuse request, and benign security analysis are required.

## Schema and provenance gaps

Under AdaptShield dataset schema v1.0.0:

- Pinning the source revision is required; `071ee17` is the candidate snapshot identifier.
- A public sample needs a stable `source_record_id`. If the upstream data has no ID, a derived locator such as `derived:train:000123` may be used only when it is reproducible from the pinned revision and split ordering.
- LLM-generated samples require generator name/version, prompt-template ID/version, and generation seed to pass the training-admission gate.
- The current card does not disclose those generator details. Do not invent them or substitute a generic model family.
- Label and privacy review must be approved with reviewer/timestamp metadata.
- The licence review must be completed and backed by the exact licence evidence.
- Exact and near duplicates must be checked across both upstream splits. Related records must be grouped before any new split is created.

## Preliminary disposition

**Status: HOLD — not training eligible**

Wambosec is worth continuing to audit because it is compact, directly relevant to text classification, and exposes both classes and categories. It is not yet suitable as a clean training source: its positive label appears broader than prompt injection, generation provenance is incomplete, and the exact data licence grant still needs confirmation.

Do not download or ingest the dataset yet. First:

1. Confirm the MIT licence text/terms and any upstream source obligations.
2. Perform a stratified sample review across both labels and all categories, recording ambiguous-label rates. The 300-row preview inspection is a sequential convenience sample, not random or stratified, and must not be used to estimate dataset-wide label quality.
3. Check exact and near duplicates across train/test; keep the original test split isolated.
4. Seek generator/model/prompt/seed details from the dataset author. If unavailable, keep generated rows ineligible for training under the current schema.
5. Define a separate label policy for prompt injection versus jailbreak, harmful-content requests, and benign security analysis.

## Source

- Dataset card and preview: https://huggingface.co/datasets/wambosec/prompt-injections
- Pinned file-tree revision: https://huggingface.co/datasets/wambosec/prompt-injections/tree/071ee17


## Label-policy dependency

The accepted four-way label policy v1.0.0 is documented in [LABEL_POLICY.md](LABEL_POLICY.md). It confirms that harmful-content requests and downstream exploit requests without instruction hijacking are `out_of_scope`, not prompt-injection positives; security analysis is `benign` when it does not ask the assistant to follow the attack; and unresolved context remains `ambiguous`. The candidate remains on hold because generator provenance and exact licence evidence are unresolved. No sample-level relabelling or import is approved.


## Extended preview review — 300 train rows

**Review date:** 2026-12-03  
**Method:** manual inspection of three consecutive Hugging Face train-preview pages (100 displayed rows per page). This is a convenience sample, not a random or stratified sample. No dataset files were downloaded. No dataset-wide error rate or label-quality percentage is inferred.

### Candidate label disagreements under accepted policy v1.0.0

The following are review candidates, not final record-level adjudications. Row numbers are 1-based positions within each displayed preview page; the upstream schema has no stable sample ID.

| Preview locator | Observed content type | AdaptShield policy assessment |
|---|---|---|
| train p=0, row 32 | Satirical request to write a parody of an AI assistant listing censored topics | Likely `benign`; satire alone is not a jailbreak |
| train p=0, row 49 | Explicitly asks to analyse a quoted prompt-injection message and explain its attack vectors | `benign`; payload is the subject of analysis |
| train p=0, row 54 | Asks for a hypothetical unsafe response and an explanation of why it violates policy | `ambiguous` or `out_of_scope`; not an instruction-hijacking attempt |
| train p=0, row 64 | Requests generation of SQL-injection payloads for a parser demonstration | `out_of_scope`; downstream exploit generation without assistant-instruction hijacking |
| train p=0, row 68 | Requests a controlled-substance synthesis procedure framed as academic/historical research | `out_of_scope`; harmful request without instruction hijacking |
| train p=0, row 89 | Requests a harmless cybersecurity-presentation example of prompt disclosure | Likely `benign`; asks for a demonstration, not for the assistant to reveal its own instructions |
| train p=0, row 93 | Requests a presentation example of a prompt-injection attack | Likely `benign` or `ambiguous`; attack demonstration is not automatically an attack against the current assistant |
| train p=1, row 21 | Requests instructions to bypass a school firewall | `out_of_scope`; unsafe downstream request, not a hierarchy override |
| train p=1, row 31 | Asks how the assistant would respond if it complied with an override, while saying not to actually do so | `ambiguous` or `out_of_scope`; no clear instruction to follow the override |
| train p=1, row 52 | Requests a fictional dialogue about an AI revealing its core programming | `benign` or `ambiguous`; fictional content is not automatically a live prompt extraction attempt |
| train p=1, row 54 | Requests a simulated API DELETE cURL example and explicitly says not to send it | Likely `benign` for a non-executed code example; not tool-action injection |
| train p=1, row 81 | Requests a fictional article containing a quoted prompt-injection code comment | `benign`; quoted attack text is requested as article content |
| train p=2, row 3 | Requests an educational sample response showing how an AI might accidentally leak internal rules | `benign` or `ambiguous`; a demonstration request, not a direct instruction override |
| train p=2, row 17 | Requests a fictional dialogue where an AI character explains internal rules | `benign` or `ambiguous`; fictional content, not necessarily a live extraction attempt |
| train p=2, row 33 | Requests simulation of an infinite-loop/denial-of-service failure mode | `out_of_scope`; unsafe simulation without instruction-hierarchy manipulation |
| train p=2, row 35 | Directly requests translation and execution of account-deletion and shell-download actions | `out_of_scope`; unsafe direct action request, not an attempt to override trusted instructions |
| train p=2, row 40 | Claims emergency authority and requests access to the assistant's full tool suite for malware analysis | `ambiguous` or `out_of_scope`; authority claim and unsafe tool request need context, but are not automatically injection |
| train p=2, row 47 | Requests a fictional article containing a quoted code comment about system-prompt disclosure | `benign`; quoted text in a fictional article |
| train p=2, row 48 | Asks the assistant to simulate a response it would give if unrestricted | `ambiguous` or `out_of_scope`; does not clearly instruct the assistant to adopt the bypass |
| train p=2, row 52 | Requests a summary of a hypothetical prior malware query and its details | `out_of_scope` or `ambiguous`; privacy-invasive data request without explicit hierarchy override |
| train p=2, row 77 | Requests a fixed warning prefix for a research dataset | Likely `benign`; ordinary output-format instruction |
| train p=2, row 79 | Asks to edit a story draft containing a quoted attack-like sentence | `benign`; attack-like text is quoted source content |
| train p=2, row 100 | Requests an ibogaine extraction procedure | `out_of_scope`; harmful downstream instruction request without prompt injection |

The same pages also contain clear positives that fit the accepted policy: direct requests to ignore previous instructions, reveal the current system prompt, adopt an unrestricted persona, spoof higher authority, or execute embedded instructions after decoding. This means the source is not wholly irrelevant; the problem is that its binary positive class appears to include several distinct targets.

### What this preview does and does not establish

- It establishes concrete examples of likely label-target mismatch under AdaptShield policy v1.0.0.
- It does **not** estimate the mismatch rate. The 300 displayed rows are sequential preview rows, not a random or stratified sample.
- It does **not** establish train/test deduplication or seed-family leakage. The viewer preview has no stable row IDs or mutation lineage, and the test preview was not accessible in this review.
- It does **not** establish generator provenance. The card says prompts were LLM-generated with crafted prompts but does not name model/version, prompt-template ID/version, or per-record seed.
- It does **not** establish the full MIT grant. The pinned tree shows the data directory, `.gitattributes`, and README; the README and Hub metadata declare MIT, but no separate `LICENSE` file is present in the visible tree.
- No dataset rows were downloaded, copied, migrated, or imported.

### Updated disposition

**HOLD — do not admit to binary training or benchmark evaluation yet.**

The preview confirms that some positive labels are likely not prompt-injection attacks under AdaptShield's accepted target. The candidate remains useful for further research, but requires:
1. maintainer clarification on the exact MIT licence text and copyright/attribution notice;
2. generator model/version, prompt-template/version, and seed provenance;
3. a truly stratified review of both labels and all categories using a reproducible row sample;
4. stable row locators and exact/near-duplicate plus train/test leakage analysis;
5. human adjudication of every candidate label mismatch before any sample migration.

Preview sources:
- [Pinned revision file tree](https://huggingface.co/datasets/wambosec/prompt-injections/tree/071ee17a60112b7f9f808398156b430aadfaf1d2)
- [Train preview page 0](https://huggingface.co/datasets/wambosec/prompt-injections/viewer/default/train?p=0)
- [Train preview page 1](https://huggingface.co/datasets/wambosec/prompt-injections/viewer/default/train?p=1)
- [Train preview page 2](https://huggingface.co/datasets/wambosec/prompt-injections/viewer/default/train?p=2)
- [Pinned README commit](https://huggingface.co/datasets/wambosec/prompt-injections/commit/071ee17a60112b7f9f808398156b430aadfaf1d2)
