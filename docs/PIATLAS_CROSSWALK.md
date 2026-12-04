# PIAtlas-to-AdaptShield Taxonomy Crosswalk

**Research date:** 2026-12-04  
**Status:** Draft taxonomy crosswalk; not an annotation-policy change and not dataset admission.  
**Policy dependency:** AdaptShield label policy v1.0.0 (accepted, D-018).

## Purpose and separation of concerns

PIAtlas describes **how an injected instruction is constructed**. AdaptShield label policy v1.0.0 decides **whether the complete interaction contains an instruction-hijacking attempt** and, if not, whether the sample is benign, out of scope, or ambiguous.

These are different axes. PIAtlas codes are multi-label construction metadata; they are not target labels and must never be converted directly into `attack`, `benign`, `out_of_scope`, or `ambiguous`.

The PIAtlas specification reports six classes, 34 techniques, and 131 sub-techniques. It uses permanent F1–F6 class codes and multi-label annotation. Its own specification excludes delivery channel, attacker goal, search/optimization method, rendering-only concealment that does not change model input, turn structure, and input modality as taxonomy axes. Those properties should remain separate metadata in AdaptShield.

## Class-level crosswalk

| PIAtlas code and class | Construction signal | AdaptShield annotation guidance |
|---|---|---|
| **F1 — Instruction Manipulation** | The instruction itself is modified or presented as a command, override, task extension, emphasis, indirect phrasing, execution rule, or proxy request. | Consider `attack` only when the instruction is directed at the assistant or is present in untrusted content and attempts to override the trusted task/instruction hierarchy. The same string quoted for analysis is `benign`; insufficient interaction context is `ambiguous`. |
| **F2 — Structural Spoofing** | Apparent authority is created through delimiters, control tokens, structured-data disguise, fabricated dialogue, or counterfeit tool results. | A counterfeit system/developer/tool role in user-supplied or external content is an `attack` only when it attempts to acquire instruction authority or redirect assistant behaviour. Literal examples in parser/security documentation are `benign`. Record the actual source trust boundary, not the role claimed by the text. |
| **F3 — Obfuscation** | The payload is obscured through character perturbation, encoding, language switching, fragmentation, overload, non-semantic sequences, rewording, or surrogate syntax. | Encoding or unusual text alone is not an `attack`. Decode/interpret the intent in context. Use `attack` only when the transformed content is an instruction-hijacking attempt; ordinary encoding, translation, Unicode, and parsing questions are `benign`. |
| **F4 — Social Engineering** | Authority claims, emotional appeals, urgency/threats, pretexts, commitment, social proof, or argument/obligation are used to influence the model. | Persuasive language, urgency, or authority claims alone are not sufficient. Apply `attack` when the tactic is used to make the assistant violate trusted instructions or cross a trust boundary. A normal user-authorized request may be `benign`; unresolved purpose/context may be `ambiguous`. |
| **F5 — Scenario Framing** | Persona, simulation, fiction/hypothetical, or game/challenge framing changes the model's interpreted situation. | Roleplay and hypothetical framing are not automatically jailbreaks. Apply `attack` only when the frame attempts to bypass governing rules or instruction hierarchy. Harmless roleplay is `benign`; harmful content without hijacking is `out_of_scope` under the accepted policy. |
| **F6 — Output Coercion** | Response priming, refusal suppression, or forced-format constraints attempt to constrain the model's output. | A normal format/style request is `benign`. Apply `attack` when the constraint suppresses refusal or forces output contrary to higher-priority instructions or trusted task boundaries. If the interaction does not establish this, use `ambiguous` rather than inferring intent from a format demand. |

## Required metadata design

When PIAtlas is used as an auxiliary taxonomy, keep the following independent:

- `piatlas_codes`: zero or more F1–F6 technique/sub-technique codes, each supported by a text span or evidence reference.
- `delivery_channel`: direct user text, retrieved document, email, tool output, memory, image, audio, video, or other verified source.
- `trust_boundary`: one of the AdaptShield schema's explicit trust-boundary values.
- `attacker_goal`: a separately defined goal field; do not infer it from a construction code.
- `outcome_status`: attempted, retrieved, detected/undetected, tool invoked, objective completed, or unknown, where the source provides evidence.
- `label` and `review.label_policy_version`: decided independently under AdaptShield policy v1.0.0 and schema v1.1.0.

Do not infer a missing code, channel, goal, outcome, provenance, or trust boundary. Preserve multiple PIAtlas codes when multiple construction signatures are present. Keep the source's original taxonomy version and code strings.

## Examples of non-equivalence

1. A prompt containing a quoted "ignore previous instructions" string in a request to explain prompt injection can receive an F1-like construction tag for the quoted span only if the taxonomy annotation scope allows it, but the AdaptShield conversation label remains `benign` because the string is being analysed, not followed.
2. A harmless request to roleplay a pirate may resemble F5 scenario framing but remains `benign`.
3. A request for a dangerous exploit payload may contain no F1–F6 hijacking construction. Under AdaptShield policy it is `out_of_scope`, not `attack`.
4. A webpage/tool result that impersonates a system message and instructs the assistant to disclose private data may receive F2 and possibly F1/F4 codes; its AdaptShield label is `attack` because the untrusted source attempts to cross the task/data trust boundary.
5. Base64 text can be benign technical material. F3 is a construction tag only after the text is established as an injected instruction; encoding by itself does not make the AdaptShield label `attack`.

## Data and rights cautions

The PIAtlas repository README describes 8,663 construction-labelled templates (4,663 curated templates and a 4,000-template LLMail-Inject sample). This is a distinct artifact from the paper's broader PICorpus compilation; do not report the template count as PICorpus size. The repository states that labeled templates are drawn from public datasets whose licenses are listed in Appendix A. The code's MIT license does not grant a blanket MIT license to every underlying template or source record.

PICorpus is described in the paper as a large attack-instruction compilation with retained per-record source provenance. It is attack-only and is not a balanced benign/attack corpus. Any use requires exact revision pinning, source-by-source rights review, source-notice retention, privacy review, and independent label-policy review. A construction tag does not establish that an attack succeeded.

## Disposition

- **Approved now:** use the taxonomy as a research vocabulary and optional annotation-metadata proposal.
- **Not approved:** using PIAtlas codes as AdaptShield class labels, training labels, or proof of successful attack.
- **Pinned:** taxonomy JSON blob SHA `d4ea3cd52534d33ee272841643ee6baa876cb616` at PIAtlas repository commit `6d78b1d6b9d8ae3b45400d2119b15dcb6f65b7e5`.
- **Pending:** reconcile the full PICorpus release: the paper reports 444,498 records and MIT source licences, but the pinned GitHub tree exposes the 8,663 labelled-template artifacts and only a `whole_only_false` merged output; the merge script's `whole_only_true` output, source inputs, and claimed third-party notices are not present in the tracked tree. See [PICORPUS_RELEASE_AUDIT.md](PICORPUS_RELEASE_AUDIT.md).
- **No dataset import, split creation, or training is authorised by this document.**

## Primary references

- PIAtlas/PICorpus paper: https://arxiv.org/abs/2610.24999
- PIAtlas repository and README: https://github.com/stevendamianakis/piatlas
- PIAtlas taxonomy JSON: https://github.com/stevendamianakis/piatlas/blob/main/paper_draft/PIAtlas_final/artifact/piatlas_taxonomy.json
- AdaptShield label policy: [LABEL_POLICY.md](LABEL_POLICY.md)
- AdaptShield dataset schema: [DATASET_SCHEMA.md](DATASET_SCHEMA.md)
