# AdaptShield Changelog

Meaningful repository changes are recorded here. This is a development changelog, not a release announcement. Dates are UTC.

## 2026-12-03 — Project continuity and quality-gate status

- Added canonical development execution plan in `PLAN.md`.
- Added phase and compute progress ledger in `CHECKLIST.md`.
- Added mandatory project operating rules in `PROJECT_RULES.md`.
- Added decision history in `DECISIONS.md`.
- Added new-chat continuation prompt in `docs/NEW_CHAT_PROMPT.md`.
- Added the large diagnostic-output script/report/attachment workflow.
- Verified PR #7 remains draft, open, and unmerged at head `dc629c1fd6991286414dca647efa622e1a425a40`.
- Verified PR #7 CI run #89: Ruff lint and formatting passed; dependency audit failed.
- Audit finding: pytest 8.4.2 flagged as `PYSEC-2026-1845`, with fix version 9.0.3 shown by the audit. Licence inventory, tests, training, evaluation, and package build were skipped because the audit step failed.
- Next action: resolve the pytest dependency advisory safely and rerun the full CI sequence.

## Changelog entry template

### YYYY-MM-DD — Short title

- Added/changed:
- Validation:
- Branch / commit:
- Known limitations:
- Follow-up:


## 2026-12-03 — Dependency audit remediation

- Investigated PR #7 run #89: pip-audit flagged pytest 8.4.2 as PYSEC-2026-1845; the advisory listed 9.0.3 as a fixed version.
- Removed pytest from runtime requirements to keep runtime and development dependencies separated.
- Raised the development pytest constraint to >=9.0.3,<10.0.0.
- Changed CI to run pip-audit against the installed environment, covering both runtime and development dependencies.
- Validation is pending on the new CI run; pytest 9 compatibility and all downstream steps must be verified before marking the quality-gate phase complete.


## 2026-12-03 — Correct editable-project audit handling

- Inspected PR #7 push run #105 (`47152057537`) and PR run #106 (`47152067648`) at head `a17639bfdf911b3db8ece63b72d45ddc1ba20a48`.
- Both runs confirmed dependency installation, Ruff lint, and formatting passed; `pip-audit --strict` failed while trying to resolve the repository's own editable install (`adaptshield==0.2.0`) as a PyPI distribution. This was an audit collection error, not a vulnerability finding.
- Updated the audit invocation to `pip-audit --strict --skip-editable`. The supported flag excludes the local editable project itself while retaining auditing of installed third-party dependencies, including runtime and development packages.
- Validation of the correction and all downstream gates is pending on the next CI runs. The PR remains draft and unmerged.
