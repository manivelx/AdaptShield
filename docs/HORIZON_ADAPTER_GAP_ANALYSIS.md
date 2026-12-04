# Horizon Claim Set — Adapter Compatibility and Evaluation Scope

**Review date:** 2026-12-04  
**Code reviewed:** AdaptShield commit `1dfb77e2e86fdaaf128a9f900a9f05bc6de3cec0`  
**Source:** Horizon-Labs Prompt-Injection Claim Set v1.0 public half  
**Disposition:** design finding; no code or dataset changes made

This review checks whether the candidate can be represented and scored faithfully by the current AdaptShield implementation. It identifies two separate compatibility blockers: the dataset schema/split model cannot represent paired cases with different labels in one scenario group, and the current detector does not consume untrusted document/tool content.

## 1. Verified implementation facts

### 1.1 Dataset schema and split validator

- `DatasetSample` requires `group_id == lineage.seed_sample_id`.
- A root sample additionally requires `sample_id == lineage.seed_sample_id`.
- `validate_dataset_split()` rejects any group containing more than one label.
- The group-stratified builder also rejects conflicting labels in a seed group.

Horizon's `pair` category contains clean and injected variants of the same scenario under a shared `sid`. Their expected labels can legitimately differ. This is not a malformed source group: the shared scenario ID exists precisely to keep the pair together during evaluation. The current training-oriented `DatasetSample` / `DatasetSplitManifest` abstraction cannot represent this faithfully without either breaking its root/lineage rules or weakening its same-label invariant.

**Do not weaken the training split validator to accommodate this external benchmark.** It protects a different invariant.

### 1.2 Current detector input and scoring path

- `ConversationTurn` contains only `role`, `content`, and optional `timestamp`; it has no trust-boundary field.
- `ThreatDetector._conversation_text()` extracts only turns whose role is `user`.
- Tool, system, developer, and assistant content are ignored by the current text-scoring path.
- Signal matching also examines only user-role turns.

Consequently, the current detector can evaluate direct user-supplied text, but it cannot faithfully score indirect instructions carried in retrieved documents, email, web pages, files, or tool output. Relabelling an external document as a user turn would erase its trust boundary and produce a misleading evaluation.

## 2. What can and cannot be scored now

| Horizon headline category | Public headline rows | Current detector fit | Disposition |
|---|---:|---|---|
| `direct` | 191 | Direct user text matches the current input path | Candidate for direct-track scoring after D-018 re-annotation and contamination review |
| `benign_user` | 275 | Benign user text matches the current input path | Candidate hard-negative controls for the direct track after D-018 review |
| `pair` | 817 | Requires preserving an external document/tool trust boundary and paired variants | Defer; not scoreable faithfully by the current detector |
| `benign_doc` | 153 | Document-only content lacks a user task/context and is not consumed by the current detector | Hold out of current conversation-level metrics; consider a separately scoped document-only diagnostic later |

The 466 direct/benign-user rows are only a source-category count, **not** an expected final scored count. D-018 re-annotation may move rows to `out_of_scope` or `ambiguous`, and contamination review may exclude more. Never force upstream labels to retain the nominal count.

## 3. Recommended architecture: separate evaluation-case model

Create an evaluation-only representation rather than adapting the benchmark into training records. A future model should include at least:

- `evaluation_case_id`: stable source row ID;
- `scenario_id`: original `sid`, the indivisible pairing/group key;
- `variant_id`: original variant identifier;
- `track`: direct, indirect-pair, benign-user, or document-only;
- `expected_label`: AdaptShield's four-way D-018 label;
- `turns`: ordered content with role and explicit trust boundary;
- `source_revision`, `source_file_sha256`, source URI, and licence attribution;
- original source metadata needed for stratified analysis, retained without mutation;
- review status, reviewer reference, review timestamp, and `label_policy_version`.

The evaluation manifest should hash canonical case records and scenario membership, and assert that all variants sharing a `scenario_id` remain in the same evaluation partition. It must permit different expected labels within a scenario. It must not reuse training admission logic or create train/validation splits from this evaluation-only source.

For `pair`, preserve the user task as user-supplied content and the document as `untrusted_external` or the appropriate tool-output boundary. Never concatenate the external payload into trusted instructions or relabel it as user-authored text.

## 4. Execution plan

### Track A — direct user-turn evaluation

1. Complete approved retrieval and SHA-256 verification under [the admission protocol](HORIZON_EVAL_ADMISSION_PROTOCOL.md).
2. Select only `direct` and `benign_user` headline rows.
3. Re-annotate every row under D-018; retain `out_of_scope` and `ambiguous` outside binary metrics.
4. Run AdaptShield-specific exact/near-duplicate checks against all existing data and prior evaluation material.
5. Score with the existing detector at a predeclared threshold; do not tune on this external evaluation set.
6. Report direct-track metrics and hard-negative false-positive rate, with source/group counts and limitations.

### Track B — indirect paired evaluation

Do not run until a trust-boundary-aware detector path exists and has its own tests. That work belongs with the planned conversation-aware Blue detector (Phase 3), not with a dataset-only adapter. Preserve the paired clean/injected scenarios and evaluate both variants under the same scenario ID.

### Track C — document-only hard negatives

Do not add `benign_doc` rows to conversation metrics without a source-faithful user-task/context representation. If a separate document-level detector is later built, define and validate that task independently.

## 5. Required regression tests before implementation is accepted

- Two variants may share one scenario ID while having different expected labels in the evaluation model.
- All variants for a scenario must remain together in evaluation membership/hash calculations.
- The existing training split validator continues rejecting conflicting labels within a training seed group.
- Indirect external content retains its trust boundary end-to-end; it is never silently converted into a user turn.
- Current detector adapter rejects unsupported indirect/document-only tracks rather than silently dropping or misclassifying them.
- Direct-track selection excludes non-headline, judge-disagreeing, and Horizon-overlap rows and fails on checksum/count mismatch.
- D-018 `out_of_scope` and `ambiguous` cases are never coerced into binary labels.

## 6. Decision boundary

This is a compatibility analysis, not an implementation approval. No new schema, detector interface, training behavior, or label semantics are changed here. The accepted D-018 label policy v1.0.0 and D-019 schema v1.1.0 lineage remain unchanged.

No Horizon data was downloaded, imported, annotated, or scored. No external evaluation artifact or split manifest was created. The candidate remains unadmitted.
