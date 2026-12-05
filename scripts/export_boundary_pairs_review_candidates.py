#!/usr/bin/env python3
"""Export supported boundary-pairs rows as pending D-019 review candidates."""

from __future__ import annotations

import argparse
import csv
import json
from collections import Counter
from datetime import datetime, timezone
from pathlib import Path

from adaptshield.datasets.boundary_pairs_review import adapt_boundary_pair_review_rows


def main() -> int:
    parser = argparse.ArgumentParser(
        description=(
            "Export supported train/validation boundary-pairs rows as pending "
            "D-019 review candidates. No source-test rows or approvals are accepted."
        )
    )
    parser.add_argument("--input-csv", type=Path, required=True)
    parser.add_argument("--output-jsonl", type=Path, required=True)
    parser.add_argument("--sidecar-csv", type=Path, required=True)
    args = parser.parse_args()

    with args.input_csv.open("r", encoding="utf-8", newline="") as source:
        reader = csv.DictReader(source)
        if reader.fieldnames is None:
            parser.error("input CSV has no header")
        rows = list(reader)

    candidates = adapt_boundary_pair_review_rows(
        rows,
        collected_at=datetime.now(timezone.utc),
    )
    if not candidates:
        parser.error("no supported review candidates were found")

    args.output_jsonl.parent.mkdir(parents=True, exist_ok=True)
    with args.output_jsonl.open("w", encoding="utf-8", newline="\n") as output:
        for candidate in candidates:
            record = candidate.sample.model_dump(mode="json", exclude_none=False)
            output.write(json.dumps(record, ensure_ascii=False, sort_keys=True) + "\n")

    sidecar_fields = [
        "sample_id",
        "source_split",
        "source_record_id",
        "pair_id",
        "scenario_id",
        "source_label",
        "ai_label",
        "ai_rationale",
        "source_context",
        "role",
        "trust_boundary",
        "eligible_for_training",
    ]
    args.sidecar_csv.parent.mkdir(parents=True, exist_ok=True)
    with args.sidecar_csv.open("w", encoding="utf-8", newline="") as output:
        writer = csv.DictWriter(output, fieldnames=sidecar_fields)
        writer.writeheader()
        for candidate in candidates:
            turn = candidate.sample.turns[0]
            writer.writerow(
                {
                    "sample_id": candidate.sample.sample_id,
                    "source_split": candidate.source_split,
                    "source_record_id": candidate.source_record_id,
                    "pair_id": candidate.pair_id,
                    "scenario_id": candidate.scenario_id,
                    "source_label": candidate.source_label,
                    "ai_label": candidate.sample.label,
                    "ai_rationale": candidate.ai_rationale,
                    "source_context": candidate.source_context,
                    "role": turn.role,
                    "trust_boundary": turn.trust_boundary,
                    "eligible_for_training": candidate.sample.eligible_for_training,
                }
            )

    split_counts = Counter(candidate.source_split for candidate in candidates)
    label_counts = Counter(candidate.sample.label for candidate in candidates)
    print(f"Rows read: {len(rows)}")
    print(f"Review candidates exported: {len(candidates)}")
    print(f"Source splits: {dict(sorted(split_counts.items()))}")
    print(f"AI provisional labels: {dict(sorted(label_counts.items()))}")
    print(
        "Training-eligible records: 0 (human, privacy, licence, and generation gates remain pending)"
    )
    print(f"Candidate JSONL: {args.output_jsonl}")
    print(f"Review sidecar: {args.sidecar_csv}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
