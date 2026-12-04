from __future__ import annotations

import argparse
import json
from pathlib import Path

from adaptshield.datasets.schema import DatasetSample
from adaptshield.datasets.splits import DatasetSplitManifest
from adaptshield.training.approved import train_approved_dataset


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Train an AdaptShield candidate from D-019-approved records only."
    )
    parser.add_argument("--data", type=Path, required=True, help="D-019 JSONL records")
    parser.add_argument("--manifest", type=Path, required=True, help="Group split manifest JSON")
    parser.add_argument("--output", type=Path, required=True, help="Candidate joblib output path")
    parser.add_argument(
        "--metadata",
        type=Path,
        help="Optional model provenance JSON path (defaults beside --output)",
    )
    args = parser.parse_args()

    samples = [
        DatasetSample.model_validate_json(line)
        for line in args.data.read_text(encoding="utf-8").splitlines()
        if line.strip()
    ]
    manifest = DatasetSplitManifest.model_validate_json(
        args.manifest.read_text(encoding="utf-8")
    )
    result = train_approved_dataset(
        samples,
        manifest,
        model_path=args.output,
        metadata_path=args.metadata,
    )
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
