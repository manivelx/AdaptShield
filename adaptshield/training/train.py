from __future__ import annotations

import argparse
import json
from pathlib import Path

from adaptshield.services.detector import train_local_model


def main() -> None:
    parser = argparse.ArgumentParser(description="Train AdaptShield's local threat detector (offline).")
    parser.add_argument("--data", type=Path, help="Optional JSONL training dataset.")
    parser.add_argument("--output", type=Path, help="Where to save the local model artifact.")
    args = parser.parse_args()
    print(json.dumps(train_local_model(args.data or None, args.output), indent=2))


if __name__ == "__main__":
    main()
