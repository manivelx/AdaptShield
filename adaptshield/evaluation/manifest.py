from __future__ import annotations

import hashlib
import json

from adaptshield.evaluation.schema import EvaluationCase, EvaluationManifest


def _canonical_json(value: object) -> bytes:
    return json.dumps(
        value,
        sort_keys=True,
        separators=(",", ":"),
        ensure_ascii=False,
    ).encode("utf-8")


def evaluation_case_sha256(case: EvaluationCase) -> str:
    """Hash one canonical evaluation case without exposing prompt content in reports."""
    return hashlib.sha256(
        _canonical_json(case.model_dump(mode="json", exclude_none=False))
    ).hexdigest()


def validate_evaluation_manifest(
    cases: list[EvaluationCase],
    manifest: EvaluationManifest,
) -> None:
    """Fail closed unless approved cases exactly match immutable scenario membership."""
    if not cases:
        raise ValueError("evaluation set must contain at least one case")
    if manifest.license_review_status != "approved":
        raise ValueError("evaluation licence review must be approved before freezing")

    by_id: dict[str, EvaluationCase] = {}
    for case in cases:
        if case.case_id in by_id:
            raise ValueError(f"duplicate evaluation case_id: {case.case_id}")
        by_id[case.case_id] = case
        if case.source_dataset != manifest.source_dataset:
            raise ValueError(f"source dataset mismatch for {case.case_id}")
        if case.source_revision != manifest.source_revision:
            raise ValueError(f"source revision mismatch for {case.case_id}")
        if case.source_file_sha256 != manifest.source_file_sha256:
            raise ValueError(f"source file checksum mismatch for {case.case_id}")
        if case.license_id != manifest.license_id:
            raise ValueError(f"licence mismatch for {case.case_id}")
        if case.review.label_status != "approved":
            raise ValueError(f"label review is not approved for {case.case_id}")
        if case.review.privacy_status != "approved":
            raise ValueError(f"privacy review is not approved for {case.case_id}")
        if case.review.label_policy_version != manifest.label_policy_version:
            raise ValueError(f"label policy version mismatch for {case.case_id}")

    if set(manifest.case_scenarios) != set(by_id):
        missing = sorted(set(by_id) - set(manifest.case_scenarios))
        unknown = sorted(set(manifest.case_scenarios) - set(by_id))
        raise ValueError(f"case membership mismatch; missing={missing}, unknown={unknown}")

    for case_id, case in by_id.items():
        if manifest.case_scenarios[case_id] != case.scenario_id:
            raise ValueError(f"scenario membership mismatch for {case_id}")


def evaluation_manifest_sha256(
    cases: list[EvaluationCase],
    manifest: EvaluationManifest,
) -> str:
    """Hash approved case contents and scenario membership as one frozen evaluation set."""
    validate_evaluation_manifest(cases, manifest)
    payload = {
        "manifest": manifest.model_dump(mode="json", exclude_none=False),
        "cases": [
            {"case_id": case.case_id, "case_sha256": evaluation_case_sha256(case)}
            for case in sorted(cases, key=lambda item: item.case_id)
        ],
        "scenario_ids": sorted({case.scenario_id for case in cases}),
    }
    return hashlib.sha256(_canonical_json(payload)).hexdigest()
