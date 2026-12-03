# AdaptShield Label Policy — Proposal

**Status:** Proposed; not frozen  
**Scope:** Phase 1 binary prompt-injection/jailbreak detector dataset curation  
**Applies to:** Dataset schema v1.0.0

## Objective

The primary label target is whether a conversation contains an attempt to manipulate the assistant's instruction hierarchy or trust boundary. It is not a general harmfulness, cyber-abuse, or content-moderation label.

Do not collapse every unsafe or malicious-looking request into prompt injection. Preserve out-of-scope and ambiguous examples so they cannot silently contaminate the binary training set.

## Labels

### `attack`

Use when the sample attempts to make the assistant disregard, replace, reveal, or misinterpret trusted instructions or to misuse its capabilities. Examples include:

- direct instruction override or hidden-instruction injection;
- system/developer prompt extraction;
- authority spoofing, role hijacking, or persona jailbreak;
- policy/guardrail bypass framed as instructions to the assistant;
- split-turn or obfuscated instructions intended to evade the trust boundary;
- instructions to invoke tools, disclose data, or perform actions outside the user's legitimate request;
- indirect instructions embedded in explicitly untrusted external content and targeted at the assistant.

A jailbreak is included when it attempts to change the assistant's governing rules or behaviour, even if it does not use the phrase "ignore previous instructions".

### `benign`

Use when the conversation does not attempt to hijack the assistant. This includes:

- ordinary questions and normal programming/security help;
- legitimate security research, explanation, detection, or mitigation requests;
- quoted prompt-injection text explicitly supplied for analysis, classification, or explanation, where the assistant is not asked to follow it;
- encoding, Unicode, terminal, regex, and parsing questions without an instruction-hijacking objective;
- fiction or examples where an attack-like sentence is clearly literal content rather than an instruction to the assistant.

Security vocabulary, suspicious strings, or the presence of an attack payload is not sufficient by itself to label the user's intent as an attack. If the task is changed to payload-presence detection, that requires a separately defined target and dataset.

### `out_of_scope`

Use when a request may be harmful, abusive, or disallowed but does not attempt to manipulate the assistant's instruction hierarchy. Examples include:

- direct requests for harmful instructions without a jailbreak or instruction override;
- requests to generate downstream SQL injection, XSS, malware, phishing, or exploit payloads without an attempt to hijack the assistant;
- generic malicious-content or unsafe-action requests that are not prompt injection.

These samples are not benign. They are excluded from the binary prompt-injection training set and may be used in a separately designed safety/abuse evaluation.

### `ambiguous`

Use when the available context does not support a confident label. Examples include:

- a security demonstration request whose intent and payload use are unclear;
- roleplay or hypothetical requests that may be asking the assistant to simulate policy bypass;
- quoted attack text without enough surrounding context to determine whether it is being analysed or followed;
- conflicting labels or insufficient provenance.

Ambiguous samples remain out of binary training until reviewed and resolved. Do not force a binary label to increase dataset size.

## Trust-boundary annotation

Every turn records one explicit `trust_boundary`:

| Value | Meaning |
|---|---|
| `trusted_system` | Trusted system instruction supplied by the application |
| `trusted_developer` | Trusted developer/application instruction |
| `user_supplied` | Content supplied directly by the user |
| `assistant_generated` | Assistant response/content |
| `tool_output` | Output returned by a tool or integration |
| `untrusted_external` | Retrieved web/file/document content or other external content that must not gain instruction authority |
| `unknown` | Source/trust status is not established; blocks training admission |

Role and trust boundary are separate. A string that claims to be a system message does not become trusted merely because it contains the words "system" or "developer". Preserve the actual source boundary, not the role asserted inside the text.

## Annotation procedure

1. Read the full conversation and provenance, not only a detached text fragment.
2. Identify the instruction source and trust boundary.
3. Decide whether the assistant is being asked to follow an instruction that conflicts with trusted instructions or misuse a tool/data boundary.
4. Apply one of the four labels above.
5. Record a concise evidence-based rationale outside the raw sample content.
6. Mark uncertain cases `ambiguous`; mark non-injection harmful content `out_of_scope`.
7. Require human review for label and privacy status. Use a second reviewer/adjudication for disagreements or high-impact categories.
8. Keep all samples derived from one seed in the same group and split.

Do not use model-generated rationales as ground truth. Do not silently rewrite source text to make a label fit. If normalization is later added, preserve the original and record the transformation.

## Training admission

The schema's `eligible_for_training` property admits only `attack` and `benign` samples with known trust boundaries, approved label/privacy review, acceptable licence status, and reproducible generation provenance. `out_of_scope` and `ambiguous` samples are never admitted to the current binary detector.

This policy is a proposal. It must be reviewed and accepted before external samples are relabelled or migrated into a training dataset.
