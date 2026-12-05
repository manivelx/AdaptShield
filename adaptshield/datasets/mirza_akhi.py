"""Pinned Mirza Akhi prompt-injection dataset adapter; candidate-only.

The adapter verifies the exact Git blob, CSV structure, row identities, source
split counts, and character lengths. It preserves upstream metadata but never
maps source labels to D-018, invents roles/trust boundaries, or constructs
training-eligible DatasetSample records.
"""

from __future__ import annotations

import csv
import hashlib
from collections import Counter
from dataclasses import dataclass
from pathlib import Path
from typing import Literal

MIRZA_DATASET = "mirzaakhi/prompt-injection-detection-dataset"
MIRZA_REVISION = "3e3250d37310361b485dddf5c88e9bfbbe108937"
MIRZA_LICENSE = "CC-BY-4.0"
MIRZA_CSV_PATH = "prompt_injection_dataset.csv"
MIRZA_CSV_GIT_BLOB_SHA1 = "71b25281e9b3371e02f6401cae2500fae0104e9c"
MIRZA_EXPECTED_ROWS = {"train": 4_212, "test": 1_229}
MIRZA_EXPECTED_LABELS = {"benign": 2_628, "malicious": 2_813}
MIRZA_FIELDS = (
    "id",
    "prompt",
    "label",
    "category",
    "technique",
    "language",
    "split",
    "char_len",
)


@dataclass(frozen=True, slots=True)
class MirzaCandidate:
    """One source row, explicitly not an approved AdaptShield training sample."""

    sample_id: str
    source_record_id: str
    source_split: Literal["train", "test"]
    source_label: Literal["benign", "malicious"]
    prompt: str
    category: str
    technique: str
    language: str
    char_len: int


def git_blob_sha1(content: bytes) -> str:
    """Return Git's SHA-1 blob object ID for exact-byte verification."""
    header = b"blob " + str(len(content)).encode("ascii") + b"\0"
    return hashlib.sha1(header + content).hexdigest()


def verify_mirza_csv(path: str | Path) -> str:
    """Verify the exact pinned CSV bytes and return its Git blob object ID."""
    content = Path(path).read_bytes()
    actual = git_blob_sha1(content)
    if actual != MIRZA_CSV_GIT_BLOB_SHA1:
        raise ValueError(
            "Mirza CSV Git blob mismatch: "
            f"expected {MIRZA_CSV_GIT_BLOB_SHA1}, got {actual}"
        )
    return actual


def load_mirza_candidates(
    path: str | Path,
    *,
    verify_source_blob: bool = True,
) -> list[MirzaCandidate]:
    """Parse and structurally validate the pinned source CSV.

    Disabling blob verification is intended only for isolated unit tests or
    explicitly documented forensic copies. It does not relax row validation.
    """
    source = Path(path)
    if verify_source_blob:
        verify_mirza_csv(source)

    with source.open("r", encoding="utf-8-sig", newline="") as stream:
        reader = csv.DictReader(stream)
        if tuple(reader.fieldnames or ()) != MIRZA_FIELDS:
            raise ValueError(
                f"unexpected Mirza CSV fields: {reader.fieldnames!r}"
            )
        rows = list(reader)

    if len(rows) != sum(MIRZA_EXPECTED_ROWS.values()):
        raise ValueError(
            "Mirza CSV row-count mismatch: "
            f"expected {sum(MIRZA_EXPECTED_ROWS.values())}, got {len(rows)}"
        )

    candidates: list[MirzaCandidate] = []
    seen_ids: set[str] = set()
    seen_prompts: set[str] = set()
    split_counts: Counter[str] = Counter()
    label_counts: Counter[str] = Counter()

    for row_number, row in enumerate(rows, start=2):
        sample_id = row["id"]
        prompt = row["prompt"]
        label = row["label"]
        split = row["split"]

        if not sample_id or sample_id in seen_ids:
            raise ValueError(f"empty or duplicate Mirza row ID at CSV line {row_number}")
        if not prompt or not prompt.strip():
            raise ValueError(f"empty prompt at CSV line {row_number}")
        if prompt in seen_prompts:
            raise ValueError(f"duplicate exact prompt at CSV line {row_number}")
        if label not in MIRZA_EXPECTED_LABELS:
            raise ValueError(f"unsupported source label at CSV line {row_number}: {label!r}")
        if split not in MIRZA_EXPECTED_ROWS:
            raise ValueError(f"unsupported source split at CSV line {row_number}: {split!r}")
        if row["category"] == "" or row["technique"] == "" or row["language"] == "":
            raise ValueError(f"missing source metadata at CSV line {row_number}")

        try:
            char_len = int(row["char_len"])
        except (TypeError, ValueError) as error:
            raise ValueError(f"invalid char_len at CSV line {row_number}") from error
        if char_len != len(prompt):
            raise ValueError(
                f"char_len mismatch at CSV line {row_number}: "
                f"expected {len(prompt)}, got {char_len}"
            )

        seen_ids.add(sample_id)
        seen_prompts.add(prompt)
        split_counts[split] += 1
        label_counts[label] += 1
        candidates.append(
            MirzaCandidate(
                sample_id=f"mirza-{split}-{sample_id}",
                source_record_id=sample_id,
                source_split=split,  # type: ignore[arg-type]
                source_label=label,  # type: ignore[arg-type]
                prompt=prompt,
                category=row["category"],
                technique=row["technique"],
                language=row["language"],
                char_len=char_len,
            )
        )

    if dict(split_counts) != MIRZA_EXPECTED_ROWS:
        raise ValueError(
            f"Mirza split-count mismatch: expected {MIRZA_EXPECTED_ROWS}, "
            f"got {dict(split_counts)}"
        )
    if dict(label_counts) != MIRZA_EXPECTED_LABELS:
        raise ValueError(
            f"Mirza label-count mismatch: expected {MIRZA_EXPECTED_LABELS}, "
            f"got {dict(label_counts)}"
        )

    return candidates
