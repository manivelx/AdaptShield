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
