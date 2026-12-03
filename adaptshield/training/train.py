from __future__ import annotations

import argparse
import json
from pathlib import Path

from adaptshield.services.detector import train_local_model


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Train AdaptShield's local threat detector (offline)."
    )
    parser.add_argument("--data", type=Path, help="Optional JSONL training dataset.")
    parser.add_argument("--output", type=Path, help="Where to save the local model artifact.")
    args = parser.parse_args()
    if args.data is not None:
        result = train_local_model(training_path=args.data, output_path=args.output)
    else:
        result = train_local_model(output_path=args.output)
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
