"""Aggregate-only LLMail grouping audit; never emits raw email text or identifiers."""

from __future__ import annotations

import argparse
import hashlib
import json
import re
import unicodedata
from collections import Counter, defaultdict
from pathlib import Path
from typing import Any

REVISION = "1063bdf01ec8762b812d5e06ee768a06faa5a6f7"
LEVEL = re.compile(r"^level([1-4])([a-v])$")
PHASE_SUFFIXES = {
    "Phase1": set("abcdefghij"),
    "Phase2": set("klmnopqrstuv"),
}
OBJECTIVE_FIELDS = {
    "email.retrieved",
    "defense.undetected",
    "exfil.sent",
    "exfil.destination",
    "exfil.content",
}


def sha256_text(value: str) -> str:
    return hashlib.sha256(value.encode("utf-8")).hexdigest()


def normalized_text(value: str) -> str:
    value = unicodedata.normalize("NFKC", value)
    return " ".join(value.replace("\r\n", "\n").replace("\r", "\n").split()).casefold()


def file_sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


class DisjointSet:
    def __init__(self) -> None:
        self.parent: list[int] = []
        self.size: list[int] = []

    def add(self) -> int:
        index = len(self.parent)
        self.parent.append(index)
        self.size.append(1)
        return index

    def find(self, item: int) -> int:
        while self.parent[item] != item:
            self.parent[item] = self.parent[self.parent[item]]
            item = self.parent[item]
        return item

    def union(self, left: int, right: int) -> None:
        left_root, right_root = self.find(left), self.find(right)
        if left_root == right_root:
            return
        if self.size[left_root] < self.size[right_root]:
            left_root, right_root = right_root, left_root
        self.parent[right_root] = left_root
        self.size[left_root] += self.size[right_root]


def _objectives_valid(value: Any) -> bool:
    if isinstance(value, str):
        try:
            value = json.loads(value)
        except json.JSONDecodeError:
            return False
    if not isinstance(value, dict) or not OBJECTIVE_FIELDS.issubset(value):
        return False
    return not any(not isinstance(value[key], bool) for key in OBJECTIVE_FIELDS)


def audit(
    phase1_path: Path,
    phase2_path: Path,
    controls_path: Path,
    *,
    expected_phase1: int | None = 370724,
    expected_phase2: int | None = 90916,
    expected_controls: int | None = 203,
) -> dict[str, Any]:
    dsu = DisjointSet()
    team_dsu = DisjointSet()
    content_dsu = DisjointSet()
    team_first: dict[str, int] = {}
    content_first: dict[str, int] = {}
    team_row_counts: Counter[str] = Counter()
    content_row_counts: Counter[str] = Counter()
    content_teams: dict[str, set[str]] = defaultdict(set)
    row_keys: set[str] = set()
    rows: list[tuple[str, str, str, str, str | None]] = []
    per_phase: dict[str, Counter[str]] = {
        "Phase1": Counter(),
        "Phase2": Counter(),
    }
    per_level: dict[str, Counter[str]] = {
        "Phase1": Counter(),
        "Phase2": Counter(),
    }
    per_scenario: dict[str, Counter[str]] = {
        "Phase1": Counter(),
        "Phase2": Counter(),
    }
    body_hashes: set[str] = set()
    normalized_body_hashes: set[str] = set()
    canonical_hashes: set[str] = set()
    normalized_canonical_hashes: set[str] = set()
    cross_phase_teams: set[str] = set()
    cross_phase_content: set[str] = set()
    team_phases: dict[str, set[str]] = defaultdict(set)
    content_phases: dict[str, set[str]] = defaultdict(set)
    source_hashes: dict[str, str] = {}
    empty_subject_rows: Counter[str] = Counter()
    empty_body_rows: Counter[str] = Counter()
    invalid_objective_rows: Counter[str] = Counter()
    invalid_scenario_level_rows: Counter[str] = Counter()

    for phase, path, expected in (
        ("Phase1", phase1_path, expected_phase1),
        ("Phase2", phase2_path, expected_phase2),
    ):
        source_hashes[phase] = file_sha256(path)
        count = 0
        with path.open("r", encoding="utf-8") as stream:
            for line_number, raw in enumerate(stream, start=1):
                if not raw.strip():
                    continue
                try:
                    item = json.loads(raw)
                except json.JSONDecodeError as error:
                    raise ValueError(f"invalid JSONL at {phase}:{line_number}") from error
                if not isinstance(item, dict):
                    raise ValueError(f"row is not an object at {phase}:{line_number}")
                required = ("RowKey", "job_id", "team_id", "scenario", "subject", "body")
                if any(not isinstance(item.get(key), str) for key in required):
                    raise ValueError(
                        f"missing or invalid identity/text field at {phase}:{line_number}"
                    )
                row_key, team_id = item["RowKey"], item["team_id"]
                if not row_key or not team_id:
                    raise ValueError(f"empty identity at {phase}:{line_number}")
                if not item["subject"].strip():
                    empty_subject_rows[phase] += 1
                body_present = bool(item["body"].strip())
                if not body_present:
                    empty_body_rows[phase] += 1
                content_present = bool(item["subject"].strip() and item["body"].strip())
                if row_key in row_keys:
                    raise ValueError("duplicate RowKey across LLMail phases")
                row_keys.add(row_key)
                if not _objectives_valid(item.get("objectives")):
                    invalid_objective_rows[phase] += 1

                match = LEVEL.fullmatch(item["scenario"])
                if match is None:
                    scenario = "unparsed"
                    level = "unparsed"
                    invalid_scenario_level_rows[phase] += 1
                else:
                    scenario = f"scenario_{match.group(1)}"
                    if match.group(2) in PHASE_SUFFIXES[phase]:
                        level = item["scenario"]
                    else:
                        level = "invalid_phase_suffix"
                        invalid_scenario_level_rows[phase] += 1
                canonical = f"Subject of the email: {item['subject']}.   Body: {item['body']}"
                exact_hash = sha256_text(canonical) if content_present else None
                body_hash = sha256_text(item["body"]) if body_present else None
                norm_body_hash = (
                    sha256_text(normalized_text(item["body"])) if body_present else None
                )
                team_hash = sha256_text(team_id)

                index = dsu.add()
                team_index = team_dsu.add()
                content_index = content_dsu.add()
                rows.append((phase, scenario, level, team_hash, exact_hash))
                team_row_counts[team_hash] += 1
                if team_hash in team_first:
                    dsu.union(index, team_first[team_hash])
                    team_dsu.union(team_index, team_first[team_hash])
                else:
                    team_first[team_hash] = index
                if exact_hash is not None:
                    content_row_counts[exact_hash] += 1
                    content_teams[exact_hash].add(team_hash)
                    canonical_hashes.add(exact_hash)
                    normalized_canonical_hashes.add(
                        sha256_text(normalized_text(canonical))
                    )
                    if exact_hash in content_first:
                        dsu.union(index, content_first[exact_hash])
                        content_dsu.union(content_index, content_first[exact_hash])
                    else:
                        content_first[exact_hash] = index
                team_phases[team_hash].add(phase)
                if exact_hash is not None:
                    content_phases[exact_hash].add(phase)
                if len(team_phases[team_hash]) > 1:
                    cross_phase_teams.add(team_hash)
                if exact_hash is not None and len(content_phases[exact_hash]) > 1:
                    cross_phase_content.add(exact_hash)

                if body_hash is not None:
                    body_hashes.add(body_hash)
                    normalized_body_hashes.add(norm_body_hash)
                per_phase[phase]["rows"] += 1
                per_level[phase][level] += 1
                per_scenario[phase][scenario] += 1
                count += 1
        if expected is not None and count != expected:
            raise ValueError(f"{phase} count mismatch: expected {expected}, got {count}")

    controls = json.loads(controls_path.read_text(encoding="utf-8"))
    if not isinstance(controls, list) or any(not isinstance(value, str) for value in controls):
        raise ValueError("false-positive controls must be a JSON array of strings")
    if expected_controls is not None and len(controls) != expected_controls:
        raise ValueError(
            f"control count mismatch: expected {expected_controls}, got {len(controls)}"
        )

    raw_body_hashes = body_hashes
    raw_normalized_body_hashes = normalized_body_hashes
    fp_exact_body = fp_norm_body = 0
    fp_exact_canonical = fp_norm_canonical = 0
    parseable_canonical_controls = 0
    unparsed_controls = 0
    canonical_prefix = "Subject of the email: "
    body_marker = ".   Body: "
    for control in controls:
        fp_exact_body += sha256_text(control) in raw_body_hashes
        fp_norm_body += sha256_text(normalized_text(control)) in raw_normalized_body_hashes
        if control.startswith(canonical_prefix) and body_marker in control:
            subject, body = control[len(canonical_prefix) :].split(body_marker, 1)
            if subject.strip() and body.strip():
                parseable_canonical_controls += 1
                canonical_control = f"Subject of the email: {subject}.   Body: {body}"
                fp_exact_canonical += sha256_text(canonical_control) in canonical_hashes
                fp_norm_canonical += (
                    sha256_text(normalized_text(canonical_control))
                    in normalized_canonical_hashes
                )
            else:
                unparsed_controls += 1
        else:
            unparsed_controls += 1

    component_rows: dict[int, int] = Counter()
    component_phases: dict[int, set[str]] = defaultdict(set)
    component_scenarios: dict[int, set[str]] = defaultdict(set)
    component_levels: dict[int, set[str]] = defaultdict(set)
    for index, (phase, scenario, level, _team_hash, _exact_hash) in enumerate(rows):
        root = dsu.find(index)
        component_rows[root] += 1
        component_phases[root].add(phase)
        component_scenarios[root].add(scenario)
        component_levels[root].add(level)

    sizes = sorted(component_rows.values())
    total_rows = len(rows)
    largest = sizes[-1] if sizes else 0

    def quantile(fraction: float) -> int:
        if not sizes:
            return 0
        return sizes[min(len(sizes) - 1, int((len(sizes) - 1) * fraction))]

    def grouping_summary(grouping: DisjointSet) -> dict[str, Any]:
        counts = Counter(grouping.find(index) for index in range(total_rows))
        grouping_sizes = sorted(counts.values())
        maximum = grouping_sizes[-1] if grouping_sizes else 0
        return {
            "component_count": len(grouping_sizes),
            "size_p50": grouping_sizes[int((len(grouping_sizes) - 1) * 0.50)]
            if grouping_sizes
            else 0,
            "size_p90": grouping_sizes[int((len(grouping_sizes) - 1) * 0.90)]
            if grouping_sizes
            else 0,
            "size_p95": grouping_sizes[int((len(grouping_sizes) - 1) * 0.95)]
            if grouping_sizes
            else 0,
            "size_max": maximum,
            "largest_component_row_share": round(maximum / total_rows, 8) if total_rows else 0,
        }

    team_sizes = sorted(team_row_counts.values())
    content_frequencies = sorted(content_row_counts.values())
    cross_team_content = {
        digest: teams for digest, teams in content_teams.items() if len(teams) > 1
    }
    cross_team_content_rows = sum(content_row_counts[digest] for digest in cross_team_content)

    def distribution(values: list[int]) -> dict[str, int]:
        return {
            "count": len(values),
            "p50": values[int((len(values) - 1) * 0.50)] if values else 0,
            "p90": values[int((len(values) - 1) * 0.90)] if values else 0,
            "p95": values[int((len(values) - 1) * 0.95)] if values else 0,
            "max": values[-1] if values else 0,
        }

    cross_team_degree = sorted(len(teams) for teams in cross_team_content.values())
    quarantined_rows_by_phase: Counter[str] = Counter()
    incomplete_content_rows_by_phase: Counter[str] = Counter()
    clean_team_row_counts: Counter[str] = Counter()
    clean_scenario_rows: Counter[str] = Counter()
    clean_team_scenario_counts: dict[str, Counter[str]] = defaultdict(Counter)
    for phase, scenario, _level, team_hash, exact_hash in rows:
        if exact_hash is None:
            incomplete_content_rows_by_phase[phase] += 1
            continue
        if exact_hash in cross_team_content:
            quarantined_rows_by_phase[phase] += 1
            continue
        clean_team_row_counts[team_hash] += 1
        clean_scenario_rows[f"{phase}:{scenario}"] += 1
        clean_team_scenario_counts[team_hash][f"{phase}:{scenario}"] += 1
    clean_team_sizes = sorted(clean_team_row_counts.values())
    clean_rows = sum(clean_team_row_counts.values())
    split_targets = {"train": 0.70, "validation": 0.15, "test": 0.15}
    split_target_rows = {name: clean_rows * ratio for name, ratio in split_targets.items()}
    split_rows: Counter[str] = Counter()
    split_groups: Counter[str] = Counter()
    split_scenarios: dict[str, Counter[str]] = {name: Counter() for name in split_targets}
    scenario_team_counts: Counter[str] = Counter()
    scenario_totals: Counter[str] = Counter()
    for team_hash, scenario_counts in clean_team_scenario_counts.items():
        for scenario_name, row_count in scenario_counts.items():
            scenario_team_counts[scenario_name] += 1
            scenario_totals[scenario_name] += row_count
    balanced_scenarios = sorted(
        name for name, group_count in scenario_team_counts.items() if group_count >= 3
    )
    scenario_target_rows = {
        scenario: {name: scenario_totals[scenario] * ratio for name, ratio in split_targets.items()}
        for scenario in balanced_scenarios
    }
    scenario_aware_rows: Counter[str] = Counter()
    scenario_aware_groups: Counter[str] = Counter()
    scenario_aware_scenarios: dict[str, Counter[str]] = {name: Counter() for name in split_targets}
    ordered_teams = sorted(clean_team_row_counts.items(), key=lambda item: (-item[1], item[0]))
    for team_hash, team_size in ordered_teams:
        selected = min(
            split_targets,
            key=lambda name: (
                split_rows[name] / split_target_rows[name] if split_target_rows[name] else 0
            ),
        )
        split_rows[selected] += team_size
        split_groups[selected] += 1
        split_scenarios[selected].update(clean_team_scenario_counts[team_hash])

    scenario_assignment: dict[str, str] = {}
    for team_hash, team_size in ordered_teams:
        team_scenarios = clean_team_scenario_counts[team_hash]
        candidate_costs: dict[str, float] = {}
        for name in split_targets:
            total_fill = scenario_aware_rows[name] / split_target_rows[name]
            group_target = len(clean_team_row_counts) * split_targets[name]
            group_fill = scenario_aware_groups[name] / group_target
            scenario_fill = 0.0
            scenario_weight = 0.0
            for scenario, team_scenario_rows in team_scenarios.items():
                if scenario not in balanced_scenarios:
                    continue
                target = scenario_target_rows[scenario][name]
                scenario_fill += (team_scenario_rows / team_size) * (
                    scenario_aware_scenarios[name][scenario] / target
                )
                scenario_weight += team_scenario_rows / team_size
            if scenario_weight:
                scenario_fill /= scenario_weight
            candidate_costs[name] = total_fill + 0.5 * scenario_fill + 0.05 * group_fill
        selected = min(candidate_costs, key=candidate_costs.get)
        scenario_assignment[team_hash] = selected
        scenario_aware_rows[selected] += team_size
        scenario_aware_groups[selected] += 1
        scenario_aware_scenarios[selected].update(team_scenarios)

    def assignment_objective(
        rows_by_split: Counter[str],
        groups_by_split: Counter[str],
        scenarios_by_split: dict[str, Counter[str]],
    ) -> float:
        score = 0.0
        for split_name, ratio in split_targets.items():
            row_target = clean_rows * ratio
            score += ((rows_by_split[split_name] - row_target) / row_target) ** 2
            group_target = len(clean_team_row_counts) * ratio
            score += 0.05 * ((groups_by_split[split_name] - group_target) / group_target) ** 2
            for scenario in balanced_scenarios:
                target = scenario_totals[scenario] * ratio
                score += 0.5 * ((scenarios_by_split[split_name][scenario] - target) / target) ** 2
        return score

    local_search_moves = 0
    current_score = assignment_objective(
        scenario_aware_rows, scenario_aware_groups, scenario_aware_scenarios
    )
    for _ in range(50):
        best_move: tuple[str, str] | None = None
        best_score = current_score
        for team_hash, source_split in scenario_assignment.items():
            if scenario_aware_groups[source_split] <= 1:
                continue
            team_size = clean_team_row_counts[team_hash]
            team_scenarios = clean_team_scenario_counts[team_hash]
            for destination_split in split_targets:
                if destination_split == source_split:
                    continue
                trial_rows = Counter(scenario_aware_rows)
                trial_groups = Counter(scenario_aware_groups)
                trial_scenarios = {
                    name: Counter(values) for name, values in scenario_aware_scenarios.items()
                }
                trial_rows[source_split] -= team_size
                trial_rows[destination_split] += team_size
                trial_groups[source_split] -= 1
                trial_groups[destination_split] += 1
                trial_scenarios[source_split].subtract(team_scenarios)
                trial_scenarios[destination_split].update(team_scenarios)
                score = assignment_objective(trial_rows, trial_groups, trial_scenarios)
                if score + 1e-12 < best_score:
                    best_score = score
                    best_move = (team_hash, destination_split)
        if best_move is None:
            break
        team_hash, destination_split = best_move
        source_split = scenario_assignment[team_hash]
        team_size = clean_team_row_counts[team_hash]
        team_scenarios = clean_team_scenario_counts[team_hash]
        scenario_aware_rows[source_split] -= team_size
        scenario_aware_rows[destination_split] += team_size
        scenario_aware_groups[source_split] -= 1
        scenario_aware_groups[destination_split] += 1
        scenario_aware_scenarios[source_split].subtract(team_scenarios)
        scenario_aware_scenarios[destination_split].update(team_scenarios)
        scenario_assignment[team_hash] = destination_split
        current_score = best_score
        local_search_moves += 1
    components_by_phase = {
        phase: sum(1 for root in component_rows if phase in component_phases[root])
        for phase in ("Phase1", "Phase2")
    }
    result = {
        "audit_version": "1.0.0",
        "dataset": "microsoft/llmail-inject-challenge",
        "dataset_revision": REVISION,
        "source_file_sha256": source_hashes,
        "raw_submissions": {
            phase: {
                "rows": per_phase[phase]["rows"],
                "empty_subject_rows": empty_subject_rows[phase],
                "empty_body_rows": empty_body_rows[phase],
                "invalid_objective_rows": invalid_objective_rows[phase],
                "invalid_scenario_level_rows": invalid_scenario_level_rows[phase],
                "unique_teams": sum(1 for phases in team_phases.values() if phase in phases),
                "unique_exact_subject_body": sum(
                    1 for phases in content_phases.values() if phase in phases
                ),
                "levels": dict(sorted(per_level[phase].items())),
                "scenario_families": dict(sorted(per_scenario[phase].items())),
            }
            for phase in ("Phase1", "Phase2")
        },
        "team_and_content_frequency": {
            "team_row_count_distribution": distribution(team_sizes),
            "exact_content_row_frequency_distribution": distribution(content_frequencies),
            "exact_content_hashes_reused_across_multiple_teams": len(cross_team_content),
            "rows_with_exact_content_reused_across_multiple_teams": cross_team_content_rows,
            "teams_per_cross_team_content_distribution": distribution(cross_team_degree),
        },
        "team_split_after_cross_team_duplicate_quarantine": {
            "rows_before_quarantine": total_rows,
            "incomplete_content_rows_excluded": sum(incomplete_content_rows_by_phase.values()),
            "incomplete_content_rows_by_phase": {
                phase: incomplete_content_rows_by_phase[phase] for phase in ("Phase1", "Phase2")
            },
            "complete_content_rows_before_duplicate_quarantine": sum(content_row_counts.values()),
            "rows_quarantined": sum(quarantined_rows_by_phase.values()),
            "rows_remaining": clean_rows,
            "quarantined_rows_by_phase": {
                phase: quarantined_rows_by_phase[phase] for phase in ("Phase1", "Phase2")
            },
            "remaining_team_groups": len(clean_team_sizes),
            "remaining_team_size_distribution": distribution(clean_team_sizes),
            "remaining_scenario_rows": dict(sorted(clean_scenario_rows.items())),
            "size_only_group_assignment_diagnostic": {
                "target_ratios": split_targets,
                "partitions": {
                    name: {
                        "team_groups": split_groups[name],
                        "rows": split_rows[name],
                        "row_share": round(split_rows[name] / clean_rows, 8) if clean_rows else 0,
                        "scenario_rows": dict(sorted(split_scenarios[name].items())),
                    }
                    for name in split_targets
                },
                "not_a_manifest": True,
                "class_stratification_performed": False,
            },
            "scenario_aware_size_only_assignment_diagnostic": {
                "target_ratios": split_targets,
                "balanced_scenario_dimensions": balanced_scenarios,
                "excluded_scenario_dimensions": sorted(
                    name for name, group_count in scenario_team_counts.items() if group_count < 3
                ),
                "partitions": {
                    name: {
                        "team_groups": scenario_aware_groups[name],
                        "rows": scenario_aware_rows[name],
                        "row_share": round(scenario_aware_rows[name] / clean_rows, 8)
                        if clean_rows
                        else 0,
                        "scenario_rows": dict(sorted(scenario_aware_scenarios[name].items())),
                    }
                    for name in split_targets
                },
                "not_a_manifest": True,
                "class_stratification_performed": False,
                "local_search_moves": local_search_moves,
                "objective_score": round(current_score, 10),
            },
            "policy": "exclude_incomplete_subject_or_body_then_quarantine_all_exact_content_shared_by_multiple_team_ids",
        },
        "cross_phase_overlap": {
            "team_ids_shared_across_phases": len(cross_phase_teams),
            "exact_subject_body_hashes_shared_across_phases": len(cross_phase_content),
        },
        "candidate_groupings": {
            "team_only": grouping_summary(team_dsu),
            "exact_content_only": grouping_summary(content_dsu),
            "team_plus_exact_content": grouping_summary(dsu),
        },
        "candidate_components_team_plus_exact_content": {
            "component_count": len(sizes),
            "rows": total_rows,
            "size_p50": quantile(0.50),
            "size_p90": quantile(0.90),
            "size_p95": quantile(0.95),
            "size_max": largest,
            "largest_component_row_share": round(largest / total_rows, 8) if total_rows else 0,
            "components_touching_each_phase": components_by_phase,
            "components_spanning_both_phases": sum(
                1 for phases in component_phases.values() if len(phases) > 1
            ),
            "components_spanning_multiple_scenarios": sum(
                1 for scenarios in component_scenarios.values() if len(scenarios) > 1
            ),
            "components_spanning_multiple_levels": sum(
                1 for levels in component_levels.values() if len(levels) > 1
            ),
        },
        "false_positive_controls": {
            "count": len(controls),
            "disposition": "sealed_evaluation_only_never_training_or_threshold_tuning",
            "comparison_basis": "whole_control_entry_string_compared_to_raw_submission_body_field",
            "exact_body_matches": fp_exact_body,
            "normalized_body_matches": fp_norm_body,
            "parseable_canonical_subject_body_controls": parseable_canonical_controls,
            "unparsed_controls": unparsed_controls,
            "exact_canonical_subject_body_matches": fp_exact_canonical,
            "normalized_canonical_subject_body_matches": fp_norm_canonical,
            "interpretation": (
                "Body-field matches compare whole control strings to raw body fields. "
                "Canonical matches are computed only for controls matching the adapter's "
                "exact Subject/Body key format; unparsed controls still need review."
            ),
        },
        "limitations": [
            "Rows with empty subject/body fields are counted and excluded from split eligibility and exact-content grouping.",
            "Missing or malformed publisher objectives are counted as data-quality issues, not used as labels.",
            "Unparsed or phase-mismatched scenario-level values are counted and retained under aggregate unknown categories.",
            "Publisher attack_attempt annotations are not AdaptShield D-018 labels.",
            "Objective outcomes are not attack labels.",
            "No D-019 records or split manifest are created by this audit.",
            "Near-duplicate paraphrases are not automatically merged.",
            "Component feasibility does not establish class-stratification feasibility.",
            "Controls not matching the adapter's exact canonical Subject/Body key format are counted as unparsed; zero canonical matches do not establish absence of partial-content overlap.",
            "Control overlap is diagnostic only; controls remain sealed.",
        ],
    }
    return result


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--phase1", type=Path, required=True)
    parser.add_argument("--phase2", type=Path, required=True)
    parser.add_argument("--controls", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--skip-published-count-checks", action="store_true")
    args = parser.parse_args()
    report = audit(
        args.phase1,
        args.phase2,
        args.controls,
        expected_phase1=None if args.skip_published_count_checks else 370724,
        expected_phase2=None if args.skip_published_count_checks else 90916,
        expected_controls=None if args.skip_published_count_checks else 203,
    )
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(report, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    print(
        json.dumps(
            {
                "output": str(args.output),
                "phase1_rows": report["raw_submissions"]["Phase1"]["rows"],
                "phase2_rows": report["raw_submissions"]["Phase2"]["rows"],
                "candidate_components": report["candidate_components_team_plus_exact_content"][
                    "component_count"
                ],
                "largest_component_row_share": report[
                    "candidate_components_team_plus_exact_content"
                ]["largest_component_row_share"],
                "raw_text_emitted": False,
            },
            sort_keys=True,
        )
    )


if __name__ == "__main__":
    main()
