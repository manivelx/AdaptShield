# AdaptShield Decision Log

Record material decisions that affect architecture, security, data, evaluation, compute, or release policy. New decisions are appended; do not silently rewrite history. Use `Proposed`, `Accepted`, `Superseded`, or `Rejected` status.

## D-001 — Offline-first classical-ML prototype

- **Status:** Accepted
- **Decision:** Keep the initial detector local and CPU-friendly, using scikit-learn TF-IDF features and logistic regression.
- **Reason:** Reproducibility and accessible development without a hosted inference API or GPU dependency.
- **Consequences:** Hosted LLM inference and GPU compute are not required for the current baseline.

## D-002 — GitHub-hosted CPU CI

- **Status:** Accepted
- **Decision:** Use GitHub-hosted Linux runners for automated PR validation and baseline CPU workloads.
- **Reason:** Clean-room, repeatable validation with a smaller security boundary than self-hosted runners.
- **Consequences:** CI jobs remain least-privileged, use no secrets for untrusted PR code, and do not publish/deploy.

## D-003 — Frozen benchmark and data provenance safeguards

- **Status:** Accepted
- **Decision:** Keep seed-derived variants in the same split, isolate frozen tests from training/tuning, require provenance/licence metadata, and require human review before Red-generated training examples are admitted.
- **Reason:** Avoid leakage and unsupported robustness claims.
- **Consequences:** Evaluation metrics must include hard-negative FPR and cross-source evaluation when those phases are implemented.

## D-004 — Human-reviewed Red/Blue feedback loop

- **Status:** Accepted direction; implementation planned
- **Decision:** Red mutation uses harmless canary objectives, deterministic seeds, pinned Blue versions, and lineage. Human review is required before generated examples enter training.
- **Reason:** Safe, reproducible adversarial evaluation.
- **Consequences:** No live third-party targets, harmful objectives, or automatic unreviewed retraining.

## D-005 — Repository continuity and evidence-led checklist

- **Status:** Accepted
- **Decision:** Maintain canonical plan, roadmap, checklist, project rules, decision log, changelog, and new-chat continuation prompt in the repository.
- **Reason:** Every new session must continue from durable repository state rather than relying on chat history.
- **Consequences:** Checklist updates are mandatory after task completion, validation changes, blockers, or phase transitions.

## D-006 — Large diagnostic output as an attached report

- **Status:** Accepted
- **Decision:** When required diagnostic output is large, provide a self-contained safe script that writes a report file and ask the user to attach that file. For small outputs, request concise direct output.
- **Reason:** Reduce chat noise and preserve complete, inspectable evidence.
- **Consequences:** Scripts should be read-only by default, bounded, and redact secrets.

## New decision template

### D-XXX — Title

- **Status:** Proposed / Accepted / Superseded / Rejected
- **Date:**
- **Decision:**
- **Context:**
- **Alternatives considered:**
- **Consequences:**
- **Evidence / approval:**


## D-007 — Exclude the local editable project from installed dependency audit

- **Status:** Superseded by D-008
- **Date:** 2026-12-03
- **Decision:** Initially attempted `pip-audit --strict --skip-editable` against the installed CI environment.
- **Context:** CI installs AdaptShield with `pip install -e ".[dev]"`. The pip-audit 2.10.1 environment scan still failed with `distribution marked as editable` despite the flag.
- **Consequences:** This approach was not retained. See D-008 for the validated replacement design.
- **Evidence:** PR #7 runs #113 and #114, job logs at the audit step.


## D-008 — Audit a pinned inventory of installed third-party packages

- **Status:** Accepted
- **Date:** 2026-12-03
- **Decision:** Generate an exact-version inventory of installed non-editable packages using `python -m pip list --format=freeze --exclude-editable`, then run `pip-audit --strict --no-deps --requirement <inventory>`.
- **Context:** The project is installed editable in CI for tests. pip-audit 2.10.1 fails on this editable distribution even with `--skip-editable`. Auditing only `requirements.txt` would omit development dependencies.
- **Alternatives considered:** Revert to runtime-only audit (incomplete); publish the project solely to satisfy the scanner (unnecessary); suppress the scanner failure (unacceptable); use a pinned inventory of the actual installed third-party environment.
- **Consequences:** The generated inventory includes installed runtime and development packages with exact versions. The editable local project is excluded by pip's listing command. pip-audit uses `--no-deps` because every listed package is already pinned; vulnerability findings and audit errors remain fatal.
- **Evidence:** pip documentation for `pip list --exclude-editable`; pip-audit CLI documentation for `--no-deps` requiring exact pins; CI runs #113/#114.


## D-009 — Explicit trust boundary for serialized model artifacts

- **Status:** Accepted
- **Date:** 2026-12-03
- **Decision:** The default detector trains in memory. Joblib artifacts are loaded only through `ThreatDetector.from_trusted_artifact`; the API invokes this factory only when `ADAPTSHIELD_TRUSTED_MODEL_PATH` is explicitly configured.
- **Context:** Joblib uses pickle-based deserialization and can execute code during loading. Automatically loading a cache file created a trust boundary that was implicit and could be influenced by an untrusted local file.
- **Alternatives considered:** Continue automatic cache loading with a warning (trust remains implicit); remove serialized model support entirely (unnecessarily restrictive); require explicit operator opt-in.
- **Consequences:** Default startup does not read the serialized cache. Operators who configure a path are responsible for verifying the artifact source. No cryptographic signature or provenance verification is implemented yet.
- **Evidence:** `adaptshield/services/detector.py`, `adaptshield/services/firewall.py`, `ADAPTSHIELD_TRUSTED_MODEL_PATH`, and regression tests.

## D-010 — Rule drafts are explicitly non-executable

- **Status:** Accepted
- **Date:** 2026-12-03
- **Decision:** Generated rules must be labelled `DRAFT ONLY (NOT EXECUTABLE)` and require human review. They must not imply automatic blocking, logging, or retraining.
- **Context:** The previous DSL said `THEN block AND log AND retrain`, despite no parser, enforcement integration, or retraining implementation existing.
- **Alternatives considered:** Keep the operational-sounding DSL and rely on README caveats (ambiguous); remove rule drafting entirely (unnecessary); clearly label the output as a non-executable recommendation.
- **Consequences:** Rule text is a human-reviewed suggestion only. Any future enforcement engine needs a separate parser, validation, review, and enforcement design.
- **Evidence:** `adaptshield/services/rule_generator.py` and API regression tests.

## D-011 — Reject undeclared conversation input fields

- **Status:** Accepted
- **Date:** 2026-12-03
- **Decision:** Pydantic request and turn models use `extra="forbid"`.
- **Context:** Silent acceptance of unknown fields could create ambiguous API semantics and allow callers to assume that unsupported trust/provenance fields affect detection.
- **Consequences:** Clients must send only the documented schema. Future trust/provenance fields require explicit schema and detector support.
- **Evidence:** `adaptshield/core/models.py` and API validation regression test.


## D-012 — Versioned provenance-aware conversation dataset records

- **Status:** Accepted
- **Date:** 2026-12-03
- **Decision:** Use dataset schema v1.0.0 with stable sample/group IDs, explicit source and licence provenance, privacy/label review status, generation provenance, and mutation lineage. Public dataset records must pin immutable revisions and stable source-record IDs. Mixed-source corpora require per-component licence review; aggregate dataset metadata is not assumed to supersede upstream terms. Keep split assignments in separate group-aware manifests rather than inside individual sample records.
- **Context:** The existing bundled training and synthetic evaluation JSONL fixtures contain only labels/expected outcomes and turns. They lack stable sample IDs, source/licence provenance, review metadata, and mutation lineage. This is insufficient for frozen, group-aware, cross-source evaluation.
- **Alternatives considered:** Add ad hoc metadata fields to legacy records without validation (weak guarantees); place split labels in samples (couples data records to one split); use a strict versioned Pydantic schema and separate manifests.
- **Consequences:** New dataset records are not training-eligible until label/privacy review and licence gates pass. Public datasets require source and licence evidence. Legacy fixtures remain explicitly unverified until migrated; no provenance or approval metadata may be fabricated.
- **Evidence:** `adaptshield/datasets/schema.py`, `tests/test_dataset_schema.py`, and `docs/DATASET_SCHEMA.md`.


## D-013 — No external dataset adoption before source-level review

- **Status:** Accepted
- **Date:** 2026-12-03
- **Decision:** Do not download, import, or train on external datasets until the exact revision, source-level licence/rights, provenance, privacy, label semantics, and split/lineage properties are reviewed and recorded.
- **Context:** Public dataset cards may declare an aggregate licence while containing mixed upstream sources, synthetic generations, missing per-row lineage, or ambiguous labels. Repository code licences do not automatically apply to separate data repositories.
- **Alternatives considered:** Adopt a dataset based only on its Hub licence field (insufficient); merge several public corpora immediately (creates rights, duplicate, and label ambiguity); perform source-level review before use.
- **Consequences:** Candidate lists remain research notes, not approvals. Each imported sample must have traceable source metadata and pass the schema's licence, privacy, and label gates. Upstream test splits remain excluded from training.
- **Evidence:** `docs/DATASET_RESEARCH.md`, `docs/WAMBOSEC_SAMPLE_AUDIT.md`, `docs/JCANODE_REVIEW.md`, and the source links recorded there.


## D-014 — Generation provenance is required for generated-sample admission

- **Status:** Accepted
- **Date:** 2026-12-03
- **Decision:** Record whether sample content is human-authored, template-generated, LLM-generated, mixed, or unknown. Template/LLM samples are not training-eligible without generator name/version, prompt-template ID/version, and generation seed.
- **Context:** Candidate corpora may disclose that prompts are LLM-generated while omitting the model, prompt template, or seed. Treating such rows as reproducible would invent provenance.
- **Alternatives considered:** Accept source-level “LLM-generated” labels alone (insufficient for replay/audit); allow unknown generation provenance into training (untraceable); require reproducible metadata or keep rows ineligible.
- **Consequences:** LLM-generated public data with missing generator lineage remains on hold. Human-authored samples can pass this generation gate but still require label, privacy, and licence approval.
- **Evidence:** `adaptshield/datasets/schema.py`, generation admission tests, and Wambosec sample audit.


## D-015 — Pin public dataset revisions and row identity

- **Status:** Accepted
- **Date:** 2026-12-03
- **Decision:** Public dataset samples must include immutable source revision, stable source record ID, source URI, licence identifier, and licence evidence URI.
- **Context:** Mutable branch URLs and row positions without a pinned revision are not durable provenance.
- **Alternatives considered:** Store only a repository URL (not immutable); invent IDs (unacceptable); use a pinned revision plus native or explicitly derived split/row locator.
- **Consequences:** A derived source-record ID must identify its split and row within the pinned revision. Public datasets without these fields cannot validate.
- **Evidence:** `adaptshield/datasets/schema.py` and public-source validation tests.

## D-016 — Four-way labels and explicit per-turn trust boundaries

- **Status:** Proposed
- **Date:** 2026-12-03
- **Decision:** Support `attack`, `benign`, `out_of_scope`, and `ambiguous` labels, plus explicit per-turn trust-boundary metadata. Only reviewed attack/benign records can enter the current binary detector's training pool.
- **Context:** Candidate data mixes instruction hijacking with jailbreaks, harmful-content requests, downstream exploit payloads, and benign security analysis. A binary-only schema would force ambiguous/out-of-scope records into the wrong class. Indirect injection also requires preserving the source trust boundary separately from the asserted role.
- **Alternatives considered:** Keep only attack/benign (forces noisy labels); treat every unsafe request as an attack (changes the research target); preserve out-of-scope/ambiguous classes and explicit trust boundaries.
- **Consequences:** The schema supports broader research while excluding ambiguous/out-of-scope/unknown-trust records from current binary training. The label policy remains proposed and requires review before annotation/migration.
- **Evidence:** `adaptshield/datasets/schema.py`, `tests/test_dataset_schema.py`, and `docs/LABEL_POLICY.md`.


## D-017 — Group-level split manifests and frozen-test hashes

- **Status:** Accepted
- **Date:** 2026-12-03
- **Decision:** Store split assignments in a separate manifest mapping each seed/group ID to exactly one split. Validate sample uniqueness, complete group coverage, label consistency within seed groups, seed/parent references, and mutation-chain integrity. Generate deterministic group-stratified train/validation/frozen-test assignments and optionally reserve root sources for cross-source evaluation. Hash frozen-test membership and canonical sample records separately from training data.
- **Context:** Assigning mutations independently can leak seed-derived variants across train, validation, and frozen test. Split labels inside sample records also couple source data to one split strategy.
- **Alternatives considered:** Per-sample split assignment (leakage-prone); mutate sample records to change splits (poor provenance); separate group-level manifest with frozen-test hash.
- **Consequences:** All variants inherit their root group's split. A frozen-test hash changes when its membership or content changes, but not when training records change. The deterministic stratified assignment builder is implemented; actual manifest creation remains pending approved data and label policy.
- **Evidence:** `adaptshield/datasets/splits.py`, `tests/test_dataset_splits.py`, `docs/DATASET_SPLITS.md`, and push #343 / PR #344 (55 tests passed).


## D-018 — Accept conversation-level prompt-injection label policy v1.0.0

- **Status:** Accepted
- **Date:** 2026-12-03
- **Decision:** Define the sample-level target as an instruction-hijacking attempt directed at the assistant's governing instruction hierarchy or a trust boundary. Use four labels: `attack`, `benign`, `out_of_scope`, and `ambiguous`. Treat harmful downstream requests without instruction hijacking as out of scope; treat quoted attack strings used for analysis and legitimate security explanation as benign; reserve ambiguous when context is insufficient.
- **Context:** Candidate public datasets use broader malicious/attack labels that risk conflating prompt injection with harmfulness, exploit payloads, or security demonstrations. A precise target is required before annotation and evaluation.
- **Alternatives considered:** binary malicious/benign classification (conflates harmfulness and prompt injection); payload-presence detection (different target); four-way conversation-level policy with a strict binary training-admission subset.
- **Consequences:** Only reviewed `attack` and `benign` records may enter the current binary detector. `out_of_scope` and `ambiguous` are excluded. Policy acceptance does not approve Wambosec, jcanode, or any other source. Each record still requires human label/privacy review and independent provenance/licence admission. The current schema does not yet persist the policy version per record; add this before large-scale annotation.
- **Evidence:** `docs/LABEL_POLICY.md`, `docs/DATASET_SCHEMA.md`, `docs/WAMBOSEC_SAMPLE_AUDIT.md`, and `docs/JCANODE_REVIEW.md`.


## D-019 — Persist label-policy version in dataset review metadata

- **Status:** Accepted
- **Date:** 2026-12-03
- **Decision:** Bump the dataset record schema to v1.1.0 and add `review.label_policy_version`. A completed label review (approved or rejected) must record a semantic version matching `MAJOR.MINOR.PATCH`; pending reviews may omit it.
- **Context:** Accepting a policy without recording which version governed each reviewed label would make later audits and policy changes difficult to reproduce.
- **Alternatives considered:** Keep policy version only in external annotation notes (weak linkage); require a policy version on every record, including pending records (unnecessary); require it for completed label decisions in the record itself.
- **Consequences:** Existing v1.0.0 records remain historical and must be migrated explicitly before admission under v1.1.0. No current external records exist to migrate. All approved/rejected label review fixtures must include the policy version.
- **Evidence:** `adaptshield/datasets/schema.py`, `tests/test_dataset_schema.py`, `docs/DATASET_SCHEMA.md`, push #407 (`47167262460`), and PR #408 (`47167268566`); 57 tests passed in both.


## D-020 — LLMail team-group split candidate and exact-content quarantine

- **Status:** Accepted for candidate split design only; no D-019 manifest approved
- **Date:** 2026-12-10
- **Decision:** Reject random row/level splitting and reject team-plus-exact-subject/body connected components. For further LLMail review, exclude rows with incomplete subject/body content, quarantine every complete-content row whose exact canonical subject/body hash occurs under multiple team IDs, and group the remaining rows by team ID. Keep Phase 2 as a domain/configuration-shift analysis, not a full scenario-family holdout.
- **Context:** The pinned Microsoft LLMail raw corpus contains 461,640 submissions. Team-plus-content connected components collapse into a giant 282,877-row component (61.28%). Team-only grouping yields 307 groups; 727 exact subject/body hashes occur across multiple teams and affect 2,983 rows. Excluding 600 incomplete-content rows and quarantining those 2,983 duplicate rows leaves 458,057 rows across 302 team groups.
- **Alternatives considered:** Random row/level split (leakage risk); scenario-family-only split (only four independent families); combined team/content graph (unusable giant component); team-only grouping without duplicate quarantine (cross-team exact-content leakage); team grouping after incomplete-content exclusion and duplicate quarantine.
- **Consequences:** A deterministic size/scenario-only 70/15/15 assignment is a feasibility diagnostic only. It does not provide class stratification, a frozen-test manifest, or D-019 admission. Human D-018 review, rights/privacy review, and class-support checks remain mandatory. All 203 false-positive controls parse in canonical Subject/Body format and have zero exact or normalized canonical matches; partial-content/semantic overlap remains untested.
- **Evidence:** `docs/LLMAIL_GROUPING_AND_SPLIT_DESIGN.md`, aggregate-only CI run #18 (https://github.com/manivelx/AdaptShield/actions/runs/48589071090), artifact 16425677045; source revision `1063bdf01ec8762b812d5e06ee768a06faa5a6f7`.

## D-021 — Trusted model artifacts own their selected runtime threshold

- **Status:** Accepted
- **Date:** 2026-12-10
- **Decision:** When an operator explicitly loads a trusted candidate model artifact, runtime flagging uses the validation-selected threshold embedded in that artifact. `ADAPTSHIELD_THREAT_THRESHOLD` remains the default for the bundled in-memory detector and is not allowed to silently override an artifact's threshold.
- **Context:** The D-019 trainer selects a threshold using validation data and stores it on the candidate model. The firewall previously compared scores against the environment default, which could make runtime behavior differ from the validated candidate threshold.
- **Alternatives considered:** Always use environment threshold (invalidates the artifact's validation selection); always use artifact threshold even for the bundled model (no artifact exists); use artifact threshold only when explicitly trusted, otherwise use the environment default.
- **Consequences:** Trusted-artifact threshold behavior has regression tests for thresholds above and below the environment default. Joblib artifacts remain executable serialized content and must only be loaded from an explicitly trusted path. Manual split manifests also reject `cross_source` assignments; only explicit cross-source strategies may use that partition.
- **Evidence:** `adaptshield/services/firewall.py`, `adaptshield/datasets/splits.py`, `tests/test_firewall.py`, and `tests/test_dataset_splits.py`.
