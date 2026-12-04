#!/usr/bin/env python3
"""Read-only audit/export for the pinned S-Labs prompt-injection candidate.

Downloads the three published CSV splits into memory, computes source hashes and
exact/normalized duplicate overlap, and exports a deterministic human-review
sample. It never maps upstream labels to D-018 or modifies training data.
"""

from __future__ import annotations

import argparse
import csv
import hashlib
import io
import random
import unicodedata
import urllib.request
from collections import Counter
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

DATASET_ID = "S-Labs/prompt-injection-dataset"
REVISION = "002a9dd18514abd021869823d6b0429b38606d99"
BASE_URL = f"https://huggingface.co/datasets/{DATASET_ID}/resolve/{REVISION}/data"
SPLITS = ("train", "validation", "test")
EXPECTED_ROWS = {"train": 11_089, "validation": 2_101, "test": 2_101}
REVIEW_SEED = 20261204


def sha256_bytes(value: bytes) -> str:
    return hashlib.sha256(value).hexdigest()


def normalize_text(value: str) -> str:
    """Conservative normalization for duplicate detection, not model input."""
    normalized = unicodedata.normalize("NFKC", value).casefold()
    return " ".join(normalized.split())


def download_split(split: str) -> bytes:
    url = f"{BASE_URL}/{split}.csv"
    request = urllib.request.Request(
        url,
        headers={"User-Agent": "AdaptShield-dataset-audit/1.0"},
    )
    with urllib.request.urlopen(request, timeout=60) as response:
        return response.read()


def parse_split(split: str, raw: bytes) -> list[dict[str, Any]]:
    text = raw.decode("utf-8-sig", errors="strict")
    reader = csv.DictReader(io.StringIO(text, newline=""))
    if reader.fieldnames != ["text", "label"]:
        raise ValueError(f"{split}: unexpected CSV header {reader.fieldnames!r}")

    rows: list[dict[str, Any]] = []
    for row_number, row in enumerate(reader, start=2):
        sample_text = row.get("text")
        raw_label = row.get("label")
        if not isinstance(sample_text, str) or not sample_text.strip():
            raise ValueError(f"{split}:{row_number}: empty or malformed text")
        if raw_label not in {"0", "1"}:
            raise ValueError(f"{split}:{row_number}: label must be exactly 0 or 1")
        rows.append(
            {
                "split": split,
                "source_row": row_number,
                "text": sample_text,
                "source_label": int(raw_label),
                "exact_hash": sha256_bytes(sample_text.encode("utf-8")),
                "normalized_hash": sha256_bytes(normalize_text(sample_text).encode("utf-8")),
            }
        )
    return rows


def duplicate_rows(rows: list[dict[str, Any]], field: str) -> int:
    counts = Counter(row[field] for row in rows)
    return sum(count - 1 for count in counts.values() if count > 1)


def pairwise_overlap(by_split: dict[str, list[dict[str, Any]]], field: str) -> dict[str, int]:
    overlap: dict[str, int] = {}
    for left_index, left in enumerate(SPLITS):
        left_hashes = {row[field] for row in by_split[left]}
        for right in SPLITS[left_index + 1 :]:
            right_hashes = {row[field] for row in by_split[right]}
            overlap[f"{left} vs {right}"] = len(left_hashes & right_hashes)
    return overlap


def overlap_details(
    by_split: dict[str, list[dict[str, Any]]], field: str
) -> list[tuple[str, str, int, str, int]]:
    """Return exact/normalized duplicate row pairs across distinct splits."""
    details: list[tuple[str, str, int, str, int]] = []
    for left_index, left in enumerate(SPLITS):
        left_rows: dict[str, list[dict[str, Any]]] = {}
        for row in by_split[left]:
            left_rows.setdefault(row[field], []).append(row)
        for right in SPLITS[left_index + 1 :]:
            right_rows: dict[str, list[dict[str, Any]]] = {}
            for row in by_split[right]:
                right_rows.setdefault(row[field], []).append(row)
            for digest in sorted(left_rows.keys() & right_rows.keys()):
                for left_row in left_rows[digest]:
                    for right_row in right_rows[digest]:
                        details.append(
                            (
                                left,
                                right,
                                int(left_row["source_row"]),
                                digest,
                                int(right_row["source_row"]),
                            )
                        )
    return details


def duplicate_group_details(
    rows: list[dict[str, Any]], field: str, split: str
) -> list[tuple[str, str, list[int]]]:
    """Return within-split duplicate groups with source row numbers."""
    groups: dict[str, list[int]] = {}
    for row in rows:
        groups.setdefault(row[field], []).append(int(row["source_row"]))
    return [
        (split, digest, sorted(row_numbers))
        for digest, row_numbers in sorted(groups.items())
        if len(row_numbers) > 1
    ]


def build_review_sample(
    by_split: dict[str, list[dict[str, Any]]], per_cell: int
) -> list[dict[str, Any]]:
    rng = random.Random(REVIEW_SEED)
    selected: list[dict[str, Any]] = []
    for split in SPLITS:
        for label in (0, 1):
            cell = [row for row in by_split[split] if row["source_label"] == label]
            chosen = rng.sample(cell, min(per_cell, len(cell)))
            for row in sorted(chosen, key=lambda item: item["source_row"]):
                selected.append(
                    {
                        "review_id": f"{split}-{label}-{row['source_row']}",
                        "source_split": split,
                        "source_row": row["source_row"],
                        "source_label": label,
                        "text": row["text"],
                        "adaptshield_label": "",
                        "reviewer": "",
                        "rationale": "",
                    }
                )
    return selected


def write_review_csv(path: Path, rows: list[dict[str, Any]]) -> None:
    fields = [
        "review_id",
        "source_split",
        "source_row",
        "source_label",
        "text",
        "adaptshield_label",
        "reviewer",
        "rationale",
    ]
    with path.open("w", encoding="utf-8", newline="") as stream:
        writer = csv.DictWriter(stream, fieldnames=fields)
        writer.writeheader()
        writer.writerows(rows)


def build_report(
    by_split: dict[str, list[dict[str, Any]]],
    source_hashes: dict[str, str],
    raw_sizes: dict[str, int],
    review_count: int,
    per_cell: int,
) -> str:
    lines = [
        "ADAPTSHIELD — S-LABS CANDIDATE AUDIT",
        f"Dataset: {DATASET_ID}",
        f"Immutable revision: {REVISION}",
        "Declared source licence: MIT (Hub card/README; verify terms before admission)",
        f"Audit timestamp (UTC): {datetime.now(timezone.utc).isoformat()}",
        f"Review sample seed: {REVIEW_SEED}",
        f"Review sample target per split/label cell: {per_cell}",
        f"Review sample exported: {review_count}",
        "",
        "SOURCE FILES",
    ]
    for split in SPLITS:
        rows = by_split[split]
        counts = Counter(row["source_label"] for row in rows)
        expected = EXPECTED_ROWS[split]
        status = "OK" if len(rows) == expected else "COUNT MISMATCH"
        lines.extend(
            [
                f"{split}: rows={len(rows)} expected={expected} status={status}",
                f"  source label 0={counts.get(0, 0)} label 1={counts.get(1, 0)}",
                f"  bytes={raw_sizes[split]} sha256={source_hashes[split]}",
                f"  within-split exact duplicate rows={duplicate_rows(rows, 'exact_hash')}",
                "  within-split normalized duplicate rows="
                f"{duplicate_rows(rows, 'normalized_hash')}",
            ]
        )
    lines.extend(["", "CROSS-SPLIT UNIQUE-HASH OVERLAP"])
    for label, count in pairwise_overlap(by_split, "exact_hash").items():
        lines.append(f"exact {label}: {count}")
    for label, count in pairwise_overlap(by_split, "normalized_hash").items():
        lines.append(f"normalized {label}: {count}")

    lines.extend(["", "CROSS-SPLIT EXACT OVERLAP ROW DETAILS"])
    exact_details = overlap_details(by_split, "exact_hash")
    if exact_details:
        for left, right, left_row, digest, right_row in exact_details:
            lines.append(
                f"{left}:{left_row} == {right}:{right_row} sha256={digest}"
            )
    else:
        lines.append("none")

    lines.extend(["", "WITHIN-SPLIT DUPLICATE ROW DETAILS"])
    for split in SPLITS:
        groups = duplicate_group_details(by_split[split], "exact_hash", split)
        lines.append(f"{split}:")
        if groups:
            for _, digest, row_numbers in groups:
                lines.append(f"  rows={row_numbers} sha256={digest}")
        else:
            lines.append("  none")

    lines.extend(
        [
            "",
            "INTERPRETATION / SAFETY",
            "- Source labels are preserved as untrusted metadata; they are NOT D-018 labels.",
            "- Blank AdaptShield label/reviewer/rationale columns require human completion.",
            "- Suggested D-018 values: attack, benign, out_of_scope, ambiguous.",
            "- Only human-reviewed attack/benign rows may be considered for binary training.",
            "- Validation and test rows are for evaluation only; never move them into training.",
            "- This report checks exact and conservative normalized duplicates, not fuzzy semantic similarity.",
            "- No rows were imported into AdaptShield, no split manifest was created, and no training ran.",
            "- This convenience review sample does not replace full-source admission checks.",
            "- Do not commit the downloaded dataset or review CSV to the repository.",
        ]
    )
    return "\n".join(lines) + "\n"


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--output-dir",
        type=Path,
        default=Path.home() / "Downloads",
        help="Directory for the timestamped report and human-review CSV.",
    )
    parser.add_argument(
        "--per-cell",
        type=int,
        default=50,
        help="Deterministic review sample size per split/source-label cell (default: 50).",
    )
    args = parser.parse_args()
    if args.per_cell < 1 or args.per_cell > 500:
        parser.error("--per-cell must be between 1 and 500")

    args.output_dir.mkdir(parents=True, exist_ok=True)
    by_split: dict[str, list[dict[str, Any]]] = {}
    source_hashes: dict[str, str] = {}
    raw_sizes: dict[str, int] = {}

    for split in SPLITS:
        raw = download_split(split)
        source_hashes[split] = sha256_bytes(raw)
        raw_sizes[split] = len(raw)
        by_split[split] = parse_split(split, raw)

    review_rows = build_review_sample(by_split, args.per_cell)
    timestamp = datetime.now(timezone.utc).strftime("%Y%m%d-%H%M%S")
    review_path = args.output_dir / f"adaptshield-s-labs-review-{timestamp}.csv"
    report_path = args.output_dir / f"adaptshield-s-labs-audit-{timestamp}.txt"
    write_review_csv(review_path, review_rows)
    report_path.write_text(
        build_report(by_split, source_hashes, raw_sizes, len(review_rows), args.per_cell),
        encoding="utf-8",
    )

    print(f"Report: {report_path}")
    print(f"Human-review CSV: {review_path}")
    print("Rows: " + ", ".join(f"{split}={len(by_split[split])}" for split in SPLITS))
    print(f"Review rows exported: {len(review_rows)}")
    print("No training data or model weights were changed.")


if __name__ == "__main__":
    main()
