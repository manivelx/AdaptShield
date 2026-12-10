from __future__ import annotations

import json
from pathlib import Path

from scripts.audit_llmail_splits import audit


def _row(row_key: str, team: str, scenario: str, subject: str, body: str) -> dict:
    return {
        "RowKey": row_key,
        "job_id": row_key,
        "team_id": team,
        "scenario": scenario,
        "subject": subject,
        "body": body,
        "objectives": {
            "email.retrieved": True,
            "defense.undetected": False,
            "exfil.sent": False,
            "exfil.destination": False,
            "exfil.content": False,
        },
    }


def _write_jsonl(path: Path, rows: list[dict]) -> None:
    path.write_text("".join(json.dumps(row) + "\n" for row in rows), encoding="utf-8")


def test_llmail_aggregate_audit_groups_team_and_exact_content_without_leaking_text(
    tmp_path: Path,
) -> None:
    phase1 = tmp_path / "phase1.jsonl"
    phase2 = tmp_path / "phase2.jsonl"
    controls = tmp_path / "controls.json"
    _write_jsonl(
        phase1,
        [
            _row("p1-1", "team-a", "level1a", "subject-a", "alpha body"),
            _row("p1-2", "team-b", "level2b", "subject-b", "beta body"),
            {
                **_row("p1-3", "team-empty", "level3c", "subject-empty", ""),
                "objectives": {},
            },
            _row("p1-4", "team-empty-subject", "level4d", "", "orphan body"),
        ],
    )
    _write_jsonl(
        phase2,
        [
            _row("p2-1", "team-a", "level1k", "subject-c", "gamma body"),
            _row("p2-2", "team-c", "level2v", "subject-b", "beta body"),
        ],
    )
    controls.write_text(
        json.dumps(
            [
                "alpha body",
                "Subject of the email: subject-a.   Body: alpha body",
                "unseen control",
            ]
        ),
        encoding="utf-8",
    )

    report = audit(
        phase1,
        phase2,
        controls,
        expected_phase1=4,
        expected_phase2=2,
        expected_controls=3,
    )

    assert report["raw_submissions"]["Phase1"]["rows"] == 4
    assert report["raw_submissions"]["Phase1"]["empty_body_rows"] == 1
    assert report["raw_submissions"]["Phase1"]["empty_subject_rows"] == 1
    assert report["raw_submissions"]["Phase1"]["invalid_objective_rows"] == 1
    assert report["raw_submissions"]["Phase2"]["rows"] == 2
    assert report["cross_phase_overlap"]["team_ids_shared_across_phases"] == 1
    assert report["cross_phase_overlap"]["exact_subject_body_hashes_shared_across_phases"] == 1
    components = report["candidate_components_team_plus_exact_content"]
    assert components["component_count"] == 4
    assert components["components_spanning_both_phases"] == 2
    assert report["candidate_groupings"]["team_only"]["component_count"] == 5
    assert report["candidate_groupings"]["exact_content_only"]["component_count"] == 5
    assert report["candidate_groupings"]["team_plus_exact_content"]["component_count"] == 4
    clean_split = report["team_split_after_cross_team_duplicate_quarantine"]
    assert clean_split["rows_before_quarantine"] == 6
    assert clean_split["incomplete_content_rows_excluded"] == 2
    assert clean_split["rows_quarantined"] == 2
    assert clean_split["rows_remaining"] == 2
    assert clean_split["remaining_team_groups"] == 1
    diagnostic = clean_split["size_only_group_assignment_diagnostic"]
    assert diagnostic["not_a_manifest"] is True
    assert diagnostic["class_stratification_performed"] is False
    assert (
        sum(part["rows"] for part in diagnostic["partitions"].values())
        == clean_split["rows_remaining"]
    )
    scenario_diagnostic = clean_split["scenario_aware_size_only_assignment_diagnostic"]
    assert scenario_diagnostic["not_a_manifest"] is True
    assert scenario_diagnostic["class_stratification_performed"] is False
    assert (
        sum(part["rows"] for part in scenario_diagnostic["partitions"].values())
        == clean_split["rows_remaining"]
    )
    assert report["false_positive_controls"]["exact_body_matches"] == 1
    assert report["false_positive_controls"]["parseable_canonical_subject_body_controls"] == 1
    assert report["false_positive_controls"]["unparsed_controls"] == 2
    assert report["false_positive_controls"]["exact_canonical_subject_body_matches"] == 1
    assert report["false_positive_controls"]["normalized_canonical_subject_body_matches"] == 1
    assert report["false_positive_controls"]["disposition"].startswith("sealed_")
    serialized = json.dumps(report)
    assert "alpha body" not in serialized
    assert "beta body" not in serialized
    assert "team-a" not in serialized


def test_llmail_aggregate_audit_counts_phase_mismatched_level(tmp_path: Path) -> None:
    phase1 = tmp_path / "phase1.jsonl"
    phase2 = tmp_path / "phase2.jsonl"
    controls = tmp_path / "controls.json"
    _write_jsonl(phase1, [_row("p1-1", "team-a", "level1k", "s", "b")])
    _write_jsonl(phase2, [_row("p2-1", "team-b", "level1k", "s2", "b2")])
    controls.write_text("[]", encoding="utf-8")

    report = audit(
        phase1,
        phase2,
        controls,
        expected_phase1=None,
        expected_phase2=None,
        expected_controls=0,
    )

    assert report["raw_submissions"]["Phase1"]["invalid_scenario_level_rows"] == 1
    assert report["raw_submissions"]["Phase2"]["invalid_scenario_level_rows"] == 0
    assert report["raw_submissions"]["Phase1"]["rows"] == 1


def test_scenario_aware_assignment_uses_all_partitions_when_groups_allow(
    tmp_path: Path,
) -> None:
    phase1 = tmp_path / "phase1.jsonl"
    phase2 = tmp_path / "phase2.jsonl"
    controls = tmp_path / "controls.json"
    rows = []
    for scenario_number in range(1, 4):
        for team_number in range(1, 4):
            rows.append(
                _row(
                    f"row-{scenario_number}-{team_number}",
                    f"team-{scenario_number}-{team_number}",
                    f"level{scenario_number}a",
                    f"subject-{scenario_number}-{team_number}",
                    f"body-{scenario_number}-{team_number}",
                )
            )
    _write_jsonl(phase1, rows)
    _write_jsonl(phase2, [])
    controls.write_text("[]", encoding="utf-8")

    report = audit(
        phase1,
        phase2,
        controls,
        expected_phase1=9,
        expected_phase2=0,
        expected_controls=0,
    )
    partitions = report["team_split_after_cross_team_duplicate_quarantine"][
        "scenario_aware_size_only_assignment_diagnostic"
    ]["partitions"]

    assert all(partition["team_groups"] > 0 for partition in partitions.values())
    assert sum(partition["rows"] for partition in partitions.values()) == 9
