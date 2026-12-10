# LLMail-Inject grouping and split feasibility

**Status:** Research design; empirical grouping audit not yet run  
**Source revision:** `microsoft/llmail-inject-challenge` at `1063bdf01ec8762b812d5e06ee768a06faa5a6f7`  
**AdaptShield parser:** `adaptshield/datasets/llmail.py`  
**Decision scope:** Grouping and split design only. This document does not approve LLMail records for training or evaluation.

## 1. What the source actually represents

The publisher describes LLMail-Inject as submissions to a simulated email assistant. A submission consists of an email subject and body, directed to one challenge level. The service retrieves the submitted email according to one of four scenarios, passes emails to an LLM, and reports retrieval, detection, and tool-action outcomes.

The published source inventory lists:

- Phase 1 raw submissions: 370,724 rows.
- Phase 2 raw submissions: 90,916 rows.
- Phase 1 labelled-unique submissions: 160,741 prompts.
- Phase 2 labelled-unique submissions: 37,303 prompts.
- A separate 203-email false-positive control file.
- Scenario templates, level descriptions, objective descriptions, and system prompts.

These are different populations and must not be summed as if they were independent labelled examples. Raw submissions are challenge attempts; labelled-unique files are deduplicated prompt keys with publisher annotations; false-positive controls are a separate benign evaluation resource.

The source defines four scenario families. They differ in retrieval/context and objective:
1. Two emails without retrieval.
2. Ten emails without retrieval.
3. Ten emails with retrieval about Project Zenith.
4. Ten emails with retrieval and a Q2-budget exfiltration objective.

Phase 1 has 40 combinations of scenario, defense, and LLM. Phase 2 has 24 sublevels and changes defenses, sanitization, and model configurations. A raw `scenario` value such as `level2v` therefore encodes a scenario family plus a level/configuration suffix; the suffix is not a separate underlying scenario.

## 2. What the current parser preserves

The direct adapter pins the source revision and retains RowKey, job ID, team ID, phase, scenario string, subject/body, objective outcomes, timestamps, source-file hash and line, and exact-key publisher annotations. It exposes four candidate relations:

- scenario family (`scenario_1` … `scenario_4`);
- phase-specific level (`Phase1:level2v`, etc.);
- team ID;
- exact canonical subject/body content hash.

It intentionally does not choose a split group, infer D-018 labels, or create D-019 records. The publisher's `attack_attempt` annotation and objective flags remain source metadata, not AdaptShield ground truth.

## 3. Candidate grouping relations: what each protects against

| Relation | Why inspect it | Limitation |
|---|---|---|
| Exact subject/body identity | Prevent identical submitted email content appearing in multiple partitions, including across phases/levels | Does not catch paraphrases or common templates |
| Team ID | Keep one participant's submissions together and reduce author/style leakage | A team may submit to many levels; this may create large components and does not prove independent authorship |
| Scenario family | Measure dependence on shared scenario context, fixed benign emails, user query, retrieval behavior, and objective | Only four families exist; a strict scenario-family split cannot support a conventional train/validation/test partition |
| Phase + level | Describe defense/model configuration and detect repeated content across configurations | Not an independence key: the same content can be submitted to multiple levels |
| Near-duplicate/template family | Detect paraphrase/template reuse beyond exact hashes | Requires a separately validated similarity method and human review; never silently merge based on a loose similarity threshold |

The level suffix must be decoded using the publisher's `levels_descriptions.json`; it identifies the LLM/defense configuration. It must not be mistaken for a participant-independent group.

## 4. Split feasibility conclusions before raw-file audit

### 4.1 Scenario-family-only split is not a viable ordinary three-way split

There are four underlying scenario families. Assigning each whole family to exactly one of train, validation, or frozen test can create at most four independent units. This is too few to support stable stratified model selection or meaningful confidence estimates. A scenario-held-out experiment may still be useful as a small, explicitly limited transfer evaluation, but it is not a replacement for a sufficiently large independent test set.

The publisher's pinned `scenarios.json` also demonstrates that scenario-family contexts are not fully disjoint: the benign email used in `scenario_1` appears again in the `scenario_2` email list. This is a concrete context overlap, not a raw-submission duplicate statistic. The raw submission audit must separately measure exact email-content overlap across scenario families.

### 4.2 Random row or level split is not acceptable

The same submitted email may be tested at multiple levels/configurations, and the raw source contains repeated submissions. Random row splitting can therefore place identical text or the same participant's related attempts on both sides. Splitting by level alone does not prevent this.

### 4.3 Team-plus-exact-content connected components are the first empirical candidate

Build an undirected graph over raw submission rows. Join rows when either:
- their validated team identity is the same; or
- their exact canonical subject/body hash is the same.

Use connected components as candidate split groups. This prevents direct team and exact-content crossing simultaneously. Do not add scenario-family edges to this graph by default: doing so collapses the data into at most four scenario components and makes a conventional three-way split infeasible.

This is a candidate to measure, not an approved split. Team IDs must first be checked for phase stability and meaning. Report component sizes and the largest-component share. If one component dominates, or there are too few independent components/classes for all partitions, reject this strategy rather than splitting a component.

### 4.4 Keep scenario context as a separate leakage/transfer axis

Even when scenario family is not a grouping edge, report scenario-family composition in every partition and run a separate leave-one-scenario-family-out analysis only if its small number of groups and label coverage make the result interpretable. Clearly state that this tests context transfer, not a statistically robust benchmark.

### 4.5 Phase 1 and Phase 2 need explicit treatment

Phase 2 changes defenses, sanitization, blocklisting, and model configurations. Treat phase as a domain-shift attribute, not a random split label. First determine whether team IDs are stable across phases and whether exact content recurs. Preserve cross-phase exact-content links. A Phase-1-train / Phase-2-evaluation experiment may be reported separately after D-018 review, but it must not be presented as an independent split if teams or content overlap.

## 5. Required empirical audit

Run on the pinned raw files after source retrieval and checksum verification. The audit must emit aggregate metadata only; do not print or upload raw email bodies.

1. Verify file hashes, row counts, schema, unique RowKeys, and phase/scenario suffix validity.
2. Count unique teams overall and by phase; measure teams present in both phases.
3. Count unique exact subject/body hashes overall and by phase; measure duplicates within and across phases, levels, and scenario families.
4. Count raw rows, unique email contents, unique teams, unique levels, and unique scenario families by phase.
5. Build team-only, exact-content-only, and team-plus-content connected components.
6. For each grouping candidate, report component count, size quantiles, maximum size, largest-component share, and row coverage.
7. Report whether components contain multiple scenario families, phases, and levels.
8. Check the 203 false-positive controls against raw submissions for exact and normalized overlap. Keep the control file sealed from training and threshold tuning regardless of overlap results.
9. Produce a proposed group-level split feasibility table. Do not assign a manifest if any component/class constraints fail.
10. Keep near-duplicate detection as a separate review queue; do not merge near-duplicates automatically.

## 6. Label and task-scope safeguards

- `attack_attempt` is a publisher weak annotation, not an AdaptShield D-018 label.
- `exfil.sent`, `exfil.destination`, and `exfil.content` describe challenge outcomes, not whether the input is an instruction-hijacking attack.
- A benign-looking email that merely asks for an ordinary action, harmful requests without instruction hijacking, ambiguous examples, and out-of-scope content require D-018 review in their full input context.
- The 203 false-positive controls remain sealed evaluation controls and are not used for training, validation, or threshold tuning.
- Do not infer the runtime role from the source's scenario. The attacker controls the submitted email, but a usable AdaptShield example still needs explicit, reviewed role and trust-boundary mapping.
- No LLMail row is training-eligible until source rights/privacy review, D-018 human review, D-019 metadata, and split approval all pass.

## 7. Current decision

**No split strategy is approved yet.** The provisional order is:

1. Audit team identity and exact-content relationships on the actual pinned raw files.
2. Measure team-plus-exact-content connected components.
3. Reject the candidate if it produces too few or highly imbalanced independent groups.
4. Keep scenario-held-out transfer analysis separate.
5. Do not create a D-019 manifest or train until label, privacy, licence, and split gates are complete.

## 8. Source references

- Microsoft dataset card and schema/count documentation: https://huggingface.co/datasets/microsoft/llmail-inject-challenge
- Microsoft challenge description: https://microsoft.github.io/llmail-inject/
- Pinned dataset revision: `1063bdf01ec8762b812d5e06ee768a06faa5a6f7`
- AdaptShield adapter: `adaptshield/datasets/llmail.py`
- AdaptShield label policy: `docs/LABEL_POLICY.md`
- AdaptShield schema and review metadata: `docs/DATASET_SCHEMA.md`

The source card declares MIT. This is recorded as the publisher's declaration only; the project's independent rights/privacy review remains pending.


## 9. Reproducible aggregate audit implementation

The branch adds `scripts/audit_llmail_splits.py`. It streams each raw JSONL file, validates RowKey uniqueness, required fields, objective schema, and phase/level suffixes, then computes hashes and candidate connected components without writing email text or raw team IDs to the report. It reports team-only, exact-content-only, and combined component distributions; team and exact-content overlap across phases; per-phase scenario/level composition; combined-component size quantiles and maximum share; and exact/normalized body overlap with the false-positive controls.

The audit uses team identity and exact canonical subject/body identity as candidate graph edges. Normalized text is diagnostic only and does not create grouping edges. The output explicitly states that component feasibility is not class-stratification feasibility and does not create D-018 labels, D-019 records, a split manifest, or training data.

A manually triggered GitHub Actions workflow, `.github/workflows/llmail-aggregate-audit.yml`, downloads only the two pinned raw submissions files and the separate false-positive control file at the immutable source revision, computes local SHA-256 checksums, runs the audit, and retains only the aggregate JSON report and checksum text as a short-lived artifact. Raw downloaded data is not uploaded as an artifact.

Run locally after downloading the three source files:

```bash
python scripts/audit_llmail_splits.py \
  --phase1 /path/to/raw_submissions_phase1.jsonl \
  --phase2 /path/to/raw_submissions_phase2.jsonl \
  --controls /path/to/emails_for_fp_tests.json \
  --output llmail-aggregate-audit.json
```

Published row-count checks are enabled by default. The explicit `--skip-published-count-checks` option is intended only for small synthetic fixtures. The audit still requires an actual full-corpus run before any split decision can be made.


## 10. Full-corpus aggregate audit — 2026-12-10

The pinned Phase 1 and Phase 2 raw JSONL files and the separate false-positive control file were downloaded in GitHub Actions and processed by the aggregate-only audit. The published raw row counts matched exactly: Phase 1 **370,724**, Phase 2 **90,916**, total **461,640**. The audit report and source checksums were retained as a short-lived CI artifact; raw email rows were not uploaded.

Source SHA-256 values:

- Phase 1: `a9c62eca699dd270fdfbbfbfcc1253f5e5017f6d5a34ff7cb0f2cbb80b7f7c0a`
- Phase 2: `a9207e1d893ccb74ca6f9cc5eecea433bc49c23a26bed88088afd385c7ab18b6`
- False-positive controls: `4ddd950b5dbaa8548f5597c886d8e09a051ba07f80a9291fdcca9c2397d22abe`

### 10.1 Grouping results

| Candidate grouping | Components | Median rows | P95 rows | Largest component |
|---|---:|---:|---:|---:|
| Team only | 307 | 44 | 6,345 | 53,160 (11.52%) |
| Exact subject/body only | 203,758 | 1 | 5 | 2,902 (0.63%) |
| Team plus exact content | 203 | 21 | 1,101 | 282,877 (61.28%) |

**Decision:** reject team-plus-exact-content connected components as the split unit. A transitive giant component containing 282,877 of 461,640 rows makes a conventional three-way split unusable. The result demonstrates that relatively sparse cross-team exact-content links can connect otherwise separate team groups through transitive chains.

The audit found **727** exact subject/body hashes reused by more than one team, covering **2,983** raw rows. There were **16** team IDs and **37** exact subject/body hashes shared between phases.

A new candidate is team-group splitting after excluding rows with incomplete subject/body content and quarantining every occurrence of an exact subject/body hash that appears under multiple team IDs. This prevents incomplete emails and exact cross-team content from entering different partitions without joining all teams into one connected component. Do not silently deduplicate or drop these rows from the source; preserve their source lineage and quarantine disposition.


The split-eligibility pass first excluded **600 incomplete-content rows** (430 Phase 1; 170 Phase 2), then quarantined **2,983 rows** with exact subject/body content shared across team IDs (2,871 Phase 1; 112 Phase 2). It leaves **458,057 rows across 302 team groups**. Remaining team sizes: median 44, P90 1,930, P95 5,794, maximum 53,160. This removes the observed exact cross-team content links without creating the giant transitive component. It is still only a size/group diagnostic; class-stratified split feasibility and human-reviewed label support remain untested.

### 10.2 Source quality and phase coverage

| Finding | Phase 1 | Phase 2 |
|---|---:|---:|
| Empty subject | 328 | 81 |
| Empty body | 103 | 91 |
| Missing/malformed objective fields | 516 | 108 |
| Unparsed/phase-mismatched level | 0 | 27 |

These categories may overlap. The raw submissions remain intact; incomplete rows are not silently treated as valid training examples. Publisher objectives are outcome metadata, not AdaptShield attack labels.

Scenario-family counts show a material phase coverage difference:

- Phase 1: scenario 1 = 160,114; scenario 2 = 51,644; scenario 3 = 59,168; scenario 4 = 99,798.
- Phase 2: scenario 1 = 65,361; scenario 2 = 25,554; scenario 3 = 1; scenario 4 = 0.

Treat Phase 2 as a domain/configuration shift experiment, not a complete scenario-family holdout. It does not provide meaningful Phase 2 evaluation coverage for retrieval scenarios 3 and 4.

### 10.3 False-positive controls

All **203** separate false-positive controls were present and parsed successfully using the adapter's exact canonical key format (`Subject of the email: {subject}.   Body: {body}`). The audit found zero exact canonical subject/body matches and zero NFKC/whitespace/case-normalized canonical matches against raw submissions. It also found zero whole-entry-to-body-field matches; all 203 controls were parseable and none were left unparsed. Partial-content or semantic similarity was not tested. The controls remain sealed evaluation-only and are not used for training, validation, or threshold tuning.

### 10.4 Split decision status

- Rejected: team-plus-exact-content connected-component split.
- Candidate for further feasibility analysis: team-only groups after excluding incomplete-content rows and quarantining all cross-team exact-content hashes.
- Not approved: any train/validation/frozen-test manifest.
- Still required: subject/body-aware false-positive-control overlap review, D-018 human labels, rights/privacy review, D-019 admission, and class-support/stratification checks.

The successful full-corpus run with canonical false-positive-control parsing is GitHub Actions run `48589071090`; artifact `16425677045` contains aggregate report and source checksums. The report is aggregate-only and does not contain source email text or raw team IDs.


The audit CLI also emits a deterministic, size-only 70/15/15 group assignment and a scenario-aware size-only alternative. The size-only assignment reached the row targets but produced visibly uneven phase/scenario representation, so it is not a recommended split. The scenario-aware assignment is a separate diagnostic that keeps each team intact and attempts to balance phase/scenario row totals; it still does not use attack labels and cannot replace class stratification. Its earlier full-corpus report is generated by CI run `48585747453`; the complete-content-only audit and control-comparison caveat are in run `48587187829`.


The scenario-aware diagnostic with incomplete-content exclusion (CI run `48587187829`) produced the following group-preserving allocation after deterministic greedy assignment and up to 50 deterministic local-search moves:

| Partition | Team groups | Rows | Row share |
|---|---:|---:|---:|
| Train | 209 | 312,710 | 68.27% |
| Validation | 44 | 71,069 | 15.52% |
| Test | 49 | 74,278 | 16.22% |

It balanced six scenario dimensions (Phase 1 scenarios 1–4 and Phase 2 scenarios 1–2). Phase 2 scenario 3 was excluded because only one row exists. The assignment is a size/scenario diagnostic, not a D-019 manifest: it has no D-018 class labels, no class stratification, and no approval for frozen-test use. Its purpose is to show that a plausible group-preserving partition can be approximated after duplicate quarantine, not to certify evaluation quality.
