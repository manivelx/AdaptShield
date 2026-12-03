# GitHub Compute Architecture

**Status:** Implemented in reviewable increments  
**Compute strategy:** GitHub-hosted compute first  
**Baseline branch:** `phase-0/baseline-hardening`  
**Architecture implementation:** `feat/github-compute-architecture`  
**Quality-gates implementation:** `feat/compute-quality-gates`

## 1. Decision

GitHub Actions hosted Linux runners are the primary automated compute environment for AdaptShield. The project remains CPU-first and offline with respect to model inference: CI must not require a hosted LLM API, external inference credentials, a GPU, or access to a user's workstation.

A developer workstation is used to edit code, inspect datasets, debug failures, run the API interactively, and review generated reports. GitHub Actions provides repeatable, clean-room validation for each pull request and selected branch push.

This is a compute-placement decision, not a reduction in the project's research scope. Larger workloads can be introduced later behind explicit resource and reproducibility gates.

## 2. Workload placement

| Workload | Initial execution location | Policy |
|---|---|---|
| Unit, integration, schema and regression tests | GitHub-hosted Ubuntu runner | Required on every pull request |
| Lint and import-order checks | GitHub-hosted Ubuntu runner | Required on every pull request |
| Formatting verification | GitHub-hosted Ubuntu runner | Required on every pull request |
| Dependency vulnerability audit | GitHub-hosted Ubuntu runner | Required on every pull request |
| Dependency licence inventory | GitHub-hosted Ubuntu runner | Report-only pending project licence policy |
| Package build | GitHub-hosted Ubuntu runner | Required on every pull request |
| Classical TF-IDF + logistic-regression training | GitHub-hosted CPU runner | Deterministic smoke run; no GPU |
| Small synthetic evaluation | GitHub-hosted CPU runner | Required; report fixture scope honestly |
| Dataset schema, hashes and split-leakage checks | GitHub-hosted CPU runner | Required as the data pipeline is implemented |
| Static type checks | GitHub-hosted CPU runner | Defer until public interfaces stabilize |
| Interactive API development and debugging | Developer workstation | Optional local workflow |
| Large-scale dataset preparation | Workstation or explicitly provisioned cloud job | Never assume hosted-runner capacity |
| Transformer fine-tuning or GPU evaluation | Separate, explicitly approved GPU environment | Not part of initial CI; never silently fall back to a paid runner |
| Release validation and provenance manifest | GitHub Actions | Required before a tagged release |

The current classifier is scikit-learn based. It does not need a local GPU or CUDA. The initial workflow should remain compatible with ordinary hosted CPU runners.

## 3. CI workflow contract

Every pull request must run a clean installation, quality checks, test suite, model-training smoke test, synthetic evaluator, and package build. Push validation must include `main`, `phase-0/**`, `feat/**`, and `refine/**`.

Workflow requirements:

- Use GitHub-hosted `ubuntu-latest` runners for the initial CPU workload.
- Set an explicit job timeout.
- Set workflow token permissions to the minimum required; the test workflow needs only `contents: read`.
- Use concurrency groups so a newer commit supersedes an obsolete run for the same branch or pull request.
- Cache pip downloads, not generated model state or mutable evaluation outputs.
- Do not use repository secrets in test jobs.
- Do not upload conversation contents, credentials, or private datasets as artifacts.
- Keep training output in a temporary runner directory.
- Fail the job when tests, lint, formatting, dependency audit, training, evaluation, or package build commands fail.
- Generate a dependency licence inventory for review. Do not invent an allowlist until the repository's own licence and distribution policy are decided.
- Do not treat a green CI run on synthetic fixtures as evidence of real-world detection accuracy.

The workflow must not publish releases, deploy services, write repository contents, or change branch protection.

## 4. Artifact and reproducibility policy

Initial CI produces no long-lived model artifact. The training smoke test writes to a temporary path and verifies that the training command completes.

The training pipeline uses a fixed classifier random state. A regression test trains two independent model artifacts and compares predictions over the same fixed probes. This checks deterministic model behavior without relying on byte-for-byte equality of serialized joblib files.

When benchmark artifacts are introduced, each report must identify:

- source commit SHA;
- Python and dependency versions;
- dataset manifest and hash;
- split-manifest hash;
- model/configuration identifier;
- random seed and threshold-selection method;
- evaluation command and timestamp;
- metrics with their evaluation-set scope.

Artifacts must not contain raw user conversations or secrets. Synthetic fixtures are safe to retain only after checking that they contain no personal or confidential content.

Do not cache trained models across commits. Do not load untrusted joblib/pickle artifacts. Any later model registry or artifact promotion flow requires a separate design and review.

## 5. Data and benchmark safeguards

GitHub Actions is the enforcement point for data-integrity tests once Phase 1 is implemented.

Required safeguards:

1. Keep all mutations derived from one seed conversation in the same data split.
2. Keep the frozen test manifest separate from training and threshold tuning.
3. Verify frozen manifest hashes in CI.
4. Reject duplicate or conflicting sample identifiers.
5. Require provenance and licence metadata for external datasets.
6. Require human review before Red-generated examples enter training.
7. Report benign false-positive rate and hard-negative false-positive rate.
8. Include cross-source evaluation; do not report only in-source results.
9. Never publish invented dataset sizes, metrics, or benchmark claims.

The current bundled 40-example training fixture and 20-case synthetic evaluation fixture are pipeline smoke data, not a representative benchmark.

## 6. Security boundaries

- CI jobs run untrusted pull-request code; grant no write token permissions.
- Do not expose secrets to pull-request test jobs.
- Pin action versions to reviewed major versions initially; a future hardening task may pin full commit SHAs with an update process.
- Avoid privileged `pull_request_target` workflows for executing contributor code.
- Do not run arbitrary commands, generated rules, or model output from datasets.
- Treat dataset files and serialized model artifacts as untrusted input.
- Keep Red mutation targets offline and restricted to harmless canary objectives.
- No workflow may send test prompts to a third-party model provider by default.

## 7. Scaling policy

Scale only when a measured workload exceeds the hosted runner's practical limits.

| Trigger | Permitted response |
|---|---|
| Test suite approaches the job timeout | Profile and split independent test jobs before increasing resources |
| Dataset checks become slow | Use deterministic sharding or a separately measured data-validation job |
| CPU training becomes too slow | Profile first; consider a larger hosted CPU runner only if available and justified |
| GPU-only model work is introduced | Create a separate opt-in GPU workflow with explicit budget, approval and data controls |
| Evaluation needs long-running jobs | Use a dedicated workflow with bounded runtime, immutable inputs and recorded provenance |

Do not add a self-hosted runner merely to avoid hosted-runner limits. A self-hosted runner expands the security boundary and requires patching, isolation, credential management, cleanup, and access controls. Any such proposal needs a threat model and explicit approval.

## 8. Implementation phases

### Compute Phase A — CI foundation
- [x] Select GitHub-hosted CPU runners as the primary automated compute.
- [x] Add this architecture document.
- [x] Trigger push validation on the Phase 0 branch family.
- [x] Apply least-privilege permissions and concurrency cancellation.
- [x] Validate the workflow on a pull request.

### Compute Phase B — Quality gates
- [x] Add lint and import-order checks with Ruff.
- [x] Add formatting verification with Ruff.
- [ ] Add type checking after public interfaces stabilize (deferred).
- [x] Add installed third-party dependency vulnerability scanning with pip-audit using a pinned `pip list --exclude-editable` inventory and `pip-audit --no-deps`; Phase B runs #121/#122 and Phase 0 runs #160/#161 passed with no known vulnerabilities found.
- [x] Add dependency licence inventory; policy enforcement remains pending a repository licence decision.
- [x] Add source and wheel package build verification.
- [x] Add deterministic training behavior and artifact-loadability regression coverage.

### Compute Phase C — Evaluation integrity
- [ ] Add dataset schema and provenance validation.
- [ ] Add group-aware split leakage tests.
- [ ] Add frozen manifest hash verification.
- [ ] Add hard-negative and cross-source reporting.
- [ ] Publish machine-readable evaluation summaries without raw conversation data.

### Compute Phase D — Scale gates
- [ ] Profile runtime and memory using recorded environments.
- [ ] Establish thresholds for when hosted CPU execution is insufficient.
- [ ] Design an opt-in GPU workflow only if a GPU-dependent model is selected.
- [ ] Document cost, security, retention and approval controls before enabling external compute.

## 9. Completion criteria for this increment

The Phase A compute foundation is complete when CI triggers for pull requests and Phase 0 pushes, workflow permissions are read-only, superseded runs are cancelled, and tests, training smoke test and synthetic evaluation complete successfully without secrets or write permissions.

Phase B quality gates are complete only when the new workflow passes. Type checking and licence-policy enforcement remain explicitly deferred for the reasons above.

A successful workflow proves that the checked-in pipeline ran in the specified environment. It does not prove production readiness, prevention capability, or real-world detection performance.
