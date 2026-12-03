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

- **Status:** Accepted
- **Date:** 2026-12-03
- **Decision:** Run `pip-audit --strict --skip-editable` against the installed CI environment.
- **Context:** CI installs AdaptShield with `pip install -e ".[dev]"`. The environment audit then attempted to look up the local editable distribution (`adaptshield==0.2.0`) on PyPI and failed because the project is not published there. This was a dependency-collection error, not a vulnerability finding.
- **Alternatives considered:** Audit only `requirements.txt` (would omit development dependencies); publish the project solely to satisfy the audit (unnecessary); suppress the failure (would weaken the gate).
- **Consequences:** pip-audit skips only the local editable project while continuing to audit installed third-party runtime and development dependencies. Vulnerability findings and strict dependency-collection failures remain fatal.
- **Evidence:** pip-audit CLI documents `--skip-editable`; PR #7 runs #105 and #106 exposed the editable-install collection issue.
