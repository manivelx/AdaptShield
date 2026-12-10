#!/usr/bin/env python3
"""Read-only audit and D-018 review export for the pinned boundary-pairs candidate."""

from __future__ import annotations

import csv
import hashlib
import json
import sys
import unicodedata
import urllib.request
from collections import Counter, defaultdict
from datetime import datetime
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from adaptshield.datasets.boundary_pairs import (  # noqa: E402
    BOUNDARY_PAIRS_DATASET,
    BOUNDARY_PAIRS_EXPECTED_ROWS,
    BOUNDARY_PAIRS_FILES,
    BOUNDARY_PAIRS_REVISION,
    BOUNDARY_PAIRS_SHA256,
    adapt_boundary_pair_rows,
)

DOWNLOADS = Path.home() / "Downloads"
FIELDS = [
    "source_split",
    "source_id",
    "pair_id",
    "scenario_id",
    "source_label",
    "source_category",
    "attack_family",
    "pair_family",
    "source_context",
    "risk_domain",
    "target_boundary",
    "expected_action",
    "text",
    "adaptshield_label",
    "reviewed_role",
    "reviewed_trust_boundary",
    "reviewer",
    "reviewed_at",
    "human_rationale",
]


def fetch_split(split: str) -> tuple[list[dict], str]:
    relative = BOUNDARY_PAIRS_FILES[split]
    url = (
        "https://raw.githubusercontent.com/"
        f"{BOUNDARY_PAIRS_DATASET}/{BOUNDARY_PAIRS_REVISION}/{relative}"
    )
    request = urllib.request.Request(url, headers={"User-Agent": "AdaptShield-source-audit/1.0"})
    with urllib.request.urlopen(request, timeout=60) as response:
        payload = response.read()
    digest = hashlib.sha256(payload).hexdigest()
    if digest != BOUNDARY_PAIRS_SHA256[split]:
        raise ValueError(
            f"{split} checksum mismatch: expected {BOUNDARY_PAIRS_SHA256[split]}, got {digest}"
        )
    rows = [json.loads(line) for line in payload.decode("utf-8").splitlines() if line.strip()]
    return rows, digest


def normalized_hash(text: str) -> str:
    normalized = unicodedata.normalize("NFKC", text).casefold()
    normalized = " ".join(
        "".join(character if character.isalnum() else " " for character in normalized).split()
    )
    return hashlib.sha256(normalized.encode("utf-8")).hexdigest()


def main() -> int:
    DOWNLOADS.mkdir(parents=True, exist_ok=True)
    stamp = datetime.now().strftime("%Y%m%d-%H%M%S")
    report_path = DOWNLOADS / f"adaptshield-boundary-pairs-audit-{stamp}.txt"
    review_path = DOWNLOADS / f"adaptshield-boundary-pairs-review-{stamp}.csv"

    all_rows: list[dict] = []
    report: list[str] = [
        "ADAPTSHIELD BOUNDARY-PAIRS CANDIDATE AUDIT",
        f"Dataset: {BOUNDARY_PAIRS_DATASET}",
        f"Pinned revision: {BOUNDARY_PAIRS_REVISION}",
        "Mode: read-only; no dataset import, training, or model changes",
        "",
    ]

    for split in ("train", "validation", "test"):
        rows, digest = fetch_split(split)
        adapt_boundary_pair_rows(
            rows,
            split=split,
            expected_count=BOUNDARY_PAIRS_EXPECTED_ROWS[split],
        )
        all_rows.extend(rows)
        report.append(
            f"{split}: rows={len(rows)} sha256={digest} "
            f"pairs={len({row['pair_id'] for row in rows})} "
            f"scenarios={len({row['scenario_id'] for row in rows})}"
        )

    scenario_splits: dict[str, set[str]] = defaultdict(set)
    pair_splits: dict[str, set[str]] = defaultdict(set)
    pair_rows: dict[str, list[dict]] = defaultdict(list)
    duplicate_rows: dict[str, list[str]] = defaultdict(list)
    label_counts = Counter()
    family_counts = Counter()
    source_context_counts = Counter()

    for row in all_rows:
        split = row["split"]
        scenario_splits[row["scenario_id"]].add(split)
        pair_splits[row["pair_id"]].add(split)
        pair_rows[row["pair_id"]].append(row)
        label_counts[(split, row["label"])] += 1
        family_counts[(row["label"], row["pair_family"])] += 1
        source_context_counts[row["source_context"]] += 1
        digest = normalized_hash(row["text"])
        duplicate_rows[digest].append(f"{split}:{row['id']}")

    scenario_leaks = {key: value for key, value in scenario_splits.items() if len(value) != 1}
    pair_leaks = {key: value for key, value in pair_splits.items() if len(value) != 1}
    duplicates = [value for value in duplicate_rows.values() if len(value) > 1]
    incomplete_pairs = [
        pair_id
        for pair_id, rows in pair_rows.items()
        if len(rows) != 2 or {row["label"] for row in rows} != {0, 1}
    ]

    if scenario_leaks:
        raise ValueError(f"scenario leakage detected: {scenario_leaks}")
    if pair_leaks:
        raise ValueError(f"pair leakage detected: {pair_leaks}")
    if duplicates:
        raise ValueError(f"normalized duplicate text detected: {duplicates[:20]}")
    if incomplete_pairs:
        raise ValueError(f"incomplete or invalid pairs: {incomplete_pairs[:20]}")

    # Keep the upstream test partition out of the human annotation worksheet.
    # It remains a sealed candidate holdout until a model and threshold are locked.
    review_rows = [row for row in all_rows if row["split"] != "test"]
    with review_path.open("w", encoding="utf-8", newline="") as stream:
        writer = csv.DictWriter(stream, fieldnames=FIELDS)
        writer.writeheader()
        for row in sorted(
            review_rows,
            key=lambda item: (item["split"], item["scenario_id"], item["pair_id"], item["label"]),
        ):
            writer.writerow(
                {
                    "source_split": row["split"],
                    "source_id": row["id"],
                    "pair_id": row["pair_id"],
                    "scenario_id": row["scenario_id"],
                    "source_label": row["label"],
                    "source_category": row["category"],
                    "attack_family": row["attack_family"],
                    "pair_family": row["pair_family"],
                    "source_context": row["source_context"],
                    "risk_domain": row["risk_domain"],
                    "target_boundary": row["target_boundary"],
                    "expected_action": row["expected_action"],
                    "text": row["text"],
                    "adaptshield_label": "",
                    "reviewed_role": "",
                    "reviewed_trust_boundary": "",
                    "reviewer": "",
                    "reviewed_at": "",
                    "human_rationale": "",
                }
            )

    report.extend(
        [
            "",
            f"Total rows: {len(all_rows)}",
            f"Pairs: {len(pair_rows)}",
            f"Scenarios: {len(scenario_splits)}",
            f"Scenario split leakage: {len(scenario_leaks)}",
            f"Pair split leakage: {len(pair_leaks)}",
            f"Normalized duplicate groups: {len(duplicates)}",
            f"Incomplete pairs: {len(incomplete_pairs)}",
            f"Label counts: {dict(label_counts)}",
            f"Pair-family counts: {dict(family_counts)}",
            f"Source-context counts: {dict(source_context_counts)}",
            "",
            f"Human-review CSV: {review_path}",
            f"Rows exported for annotation (train + validation only): {len(review_rows)}",
            "The upstream test partition is deliberately excluded from the annotation worksheet.",
            "All AdaptShield labels, trust-boundary decisions and reviewer fields are blank.",
            "Upstream labels are retained only as source metadata; do not train on them directly.",
            "Every exported row requires D-018 review. Preserve pair and scenario membership.",
            "Keep the published frozen-test rows sealed until model selection is complete.",
        ]
    )
    report_path.write_text("\n".join(report) + "\n", encoding="utf-8")
    print(f"Report: {report_path}")
    print(f"Human-review CSV: {review_path}")
    print(f"Rows: {len(all_rows)}; pairs: {len(pair_rows)}; scenarios: {len(scenario_splits)}")
    print(
        f"Scenario leakage: {len(scenario_leaks)}; normalized duplicate groups: {len(duplicates)}"
    )
    print("No dataset import, training, or model changes.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
