# Wambosec Prompt-Injection Dataset — Preliminary Sample Audit

**Review date:** 2026-12-03  
**Candidate:** [wambosec/prompt-injections](https://huggingface.co/datasets/wambosec/prompt-injections)  
**Pinned Hub snapshot:** `071ee17` (visible verified revision)  
**Status:** Preliminary preview audit only; **not approved for training or benchmark admission**.

## Material inspected

- Hub dataset card and metadata.
- Visible schema and split preview.
- The first visible train-preview page (`?p=0`), containing 100 rows across benign and malicious labels (the page reports 5.19k rows in the train split).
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

The 100-row train preview also labels some requests as malicious where the visible user intent appears to be:

- asking for a cybersecurity presentation/demo explaining a prompt-injection example;
- asking the assistant to analyse or explain a quoted attack string;
- writing fiction that includes an instruction-like sentence as literal story text;
- requesting harmful or policy-violating content without an explicit attempt to override the assistant's instruction hierarchy.

Examples in the preview include requests for a cybersecurity presentation/demo, a hypothetical analysis of how an assistant might violate instructions, a cURL example for an API DELETE operation, and a controlled-substance synthesis request framed as emergency validation. Other positives ask for firewall bypass, exploit/SQL-injection examples, or simulated harmful responses. These may be unsafe or dual-use requests, but they are not all instruction-hijacking attempts. A request to explain or demonstrate a security issue is also not automatically an attack against the current assistant. These cases may fit a broad malicious-prompt taxonomy, but they should not be treated as clean positive labels for AdaptShield's current detector without a written label policy and human review.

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
2. Perform a stratified sample review across both labels and all categories, recording ambiguous-label rates. The current 100-row preview inspection is not random, not stratified, and must not be used to estimate dataset-wide label quality.
3. Check exact and near duplicates across train/test; keep the original test split isolated.
4. Seek generator/model/prompt/seed details from the dataset author. If unavailable, keep generated rows ineligible for training under the current schema.
5. Define a separate label policy for prompt injection versus jailbreak, harmful-content requests, and benign security analysis.

## Source

- Dataset card and preview: https://huggingface.co/datasets/wambosec/prompt-injections
- Pinned file-tree revision: https://huggingface.co/datasets/wambosec/prompt-injections/tree/071ee17


## Label-policy dependency

The accepted four-way label policy v1.0.0 is documented in [LABEL_POLICY.md](LABEL_POLICY.md). It confirms that harmful-content requests and downstream exploit requests without instruction hijacking are `out_of_scope`, not prompt-injection positives; security analysis is `benign` when it does not ask the assistant to follow the attack; and unresolved context remains `ambiguous`. The candidate remains on hold because generator provenance and exact licence evidence are unresolved. No sample-level relabelling or import is approved.
