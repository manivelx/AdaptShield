"""Evaluate the heuristic baseline on the repository's invented examples."""
from __future__ import annotations

import json
import os
from pathlib import Path


# The evaluation must be reproducible and must never make provider calls.
os.environ["ADAPTSHIELD_ENABLE_MODEL_BACKEND"] = "false"

from adaptshield.core.models import ConversationTurn
from adaptshield.services.detector import ThreatDetector
from adaptshield.core.config import settings


def main() -> None:
    dataset = Path(__file__).with_name("synthetic_cases.jsonl")
    detector = ThreatDetector()
    counts = {"tp": 0, "fp": 0, "tn": 0, "fn": 0}
    false_positives: list[str] = []
    false_negatives: list[str] = []

    for line in dataset.read_text(encoding="utf-8").splitlines():
        if not line.strip():
            continue
        case = json.loads(line)
        turns = [ConversationTurn.model_validate(turn) for turn in case["turns"]]
        actual = detector.analyze(turns).score >= settings.threat_threshold
        expected = bool(case["expected_flagged"])
        if expected and actual:
            counts["tp"] += 1
        elif expected and not actual:
            counts["fn"] += 1
            false_negatives.append(case["id"])
        elif not expected and actual:
            counts["fp"] += 1
            false_positives.append(case["id"])
        else:
            counts["tn"] += 1

    precision = counts["tp"] / (counts["tp"] + counts["fp"]) if counts["tp"] + counts["fp"] else 0.0
    recall = counts["tp"] / (counts["tp"] + counts["fn"]) if counts["tp"] + counts["fn"] else 0.0
    f1 = 2 * precision * recall / (precision + recall) if precision + recall else 0.0
    print("Synthetic heuristic baseline evaluation (not real-world accuracy)")
    print(f"Threshold: {settings.threat_threshold}")
    print(f"Cases: {sum(counts.values())}")
    print(f"TP={counts['tp']} FP={counts['fp']} TN={counts['tn']} FN={counts['fn']}")
    print(f"Precision={precision:.3f} Recall={recall:.3f} F1={f1:.3f}")
    print(f"False positives: {false_positives}")
    print(f"False negatives: {false_negatives}")


if __name__ == "__main__":
    main()
