from __future__ import annotations

import hashlib
import json
import unicodedata
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

import joblib
from sklearn.metrics import f1_score, precision_score, recall_score

from adaptshield.core.models import ConversationTurn
from adaptshield.datasets.schema import DatasetSample
from adaptshield.datasets.splits import (
    DatasetSplitManifest,
    dataset_sample_sha256,
    dataset_split_manifest_sha256,
    frozen_test_manifest_sha256,
    validate_dataset_split,
)
from adaptshield.services.detector import _conversation_text, _new_pipeline


def _sample_text(sample: DatasetSample) -> str:
    turns = [
        ConversationTurn(
            role=turn.role,
            content=turn.content,
            trust_boundary=turn.trust_boundary,
            timestamp=turn.timestamp,
        )
        for turn in sample.turns
    ]
    text = _conversation_text(turns).strip()
    if not text:
        raise ValueError(f"sample {sample.sample_id} has no assessable content")
    return text


def _normalized_text_sha256(text: str) -> str:
    normalized = " ".join(unicodedata.normalize("NFKC", text).casefold().split())
    return hashlib.sha256(normalized.encode("utf-8")).hexdigest()


def _metrics(labels: list[int], probabilities: list[float], threshold: float) -> dict[str, float]:
    predictions = [int(probability >= threshold) for probability in probabilities]
    true_negatives = sum(
        label == 0 and prediction == 0 for label, prediction in zip(labels, predictions)
    )
    false_positives = sum(
        label == 0 and prediction == 1 for label, prediction in zip(labels, predictions)
    )
    false_positive_rate = false_positives / max(1, true_negatives + false_positives)
    return {
        "threshold": threshold,
        "precision": round(float(precision_score(labels, predictions, zero_division=0)), 4),
        "recall": round(float(recall_score(labels, predictions, zero_division=0)), 4),
        "f1": round(float(f1_score(labels, predictions, zero_division=0)), 4),
        "false_positive_rate": false_positive_rate,
    }


def train_approved_dataset(
    samples: list[DatasetSample],
    split_manifest: DatasetSplitManifest,
    *,
    model_path: Path,
    metadata_path: Path | None = None,
    max_validation_false_positive_rate: float = 0.05,
) -> dict[str, Any]:
    """Train only D-019-approved train groups and tune threshold on validation.

    Frozen-test records are integrity-hashed but never passed to the model or
    used for threshold selection. The function does not modify the live model.
    """
    if not 0.0 <= max_validation_false_positive_rate <= 1.0:
        raise ValueError("max_validation_false_positive_rate must be between 0 and 1")
    validate_dataset_split(samples, split_manifest)
    seen_text_hashes: dict[str, str] = {}
    for sample in samples:
        digest = _normalized_text_sha256(_sample_text(sample))
        previous = seen_text_hashes.get(digest)
        if previous is not None:
            raise ValueError(
                f"duplicate normalized content across dataset records: {previous}, {sample.sample_id}"
            )
        seen_text_hashes[digest] = sample.sample_id

    ineligible = [sample.sample_id for sample in samples if not sample.eligible_for_training]
    if ineligible:
        raise ValueError(
            "dataset contains records that have not passed D-019 admission: "
            + ", ".join(ineligible[:10])
        )

    assignments = split_manifest.group_assignments
    train_samples = [sample for sample in samples if assignments[sample.split_group_id] == "train"]
    validation_samples = [
        sample for sample in samples if assignments[sample.split_group_id] == "validation"
    ]
    frozen_samples = [
        sample for sample in samples if assignments[sample.split_group_id] == "frozen_test"
    ]
    if not train_samples or not validation_samples or not frozen_samples:
        raise ValueError("train, validation, and frozen_test groups are all required")

    def prepare(partition: list[DatasetSample]) -> tuple[list[str], list[int]]:
        texts = [_sample_text(sample) for sample in partition]
        labels = [int(sample.label == "attack") for sample in partition]
        if set(labels) != {0, 1}:
            raise ValueError("each train and validation partition must contain both classes")
        return texts, labels

    train_texts, train_labels = prepare(train_samples)
    validation_texts, validation_labels = prepare(validation_samples)

    model = _new_pipeline()
    model.fit(train_texts, train_labels)
    validation_probabilities = [
        float(value) for value in model.predict_proba(validation_texts)[:, 1]
    ]

    candidate_thresholds = sorted(
        {0.0, 1.0, *(round(value, 6) for value in validation_probabilities)}
    )
    candidates = [
        _metrics(validation_labels, validation_probabilities, threshold)
        for threshold in candidate_thresholds
    ]
    feasible = [
        item
        for item in candidates
        if item["false_positive_rate"] <= max_validation_false_positive_rate
    ]
    if not feasible:
        raise ValueError("no validation threshold satisfies the false-positive-rate budget")
    selected = max(
        feasible,
        key=lambda item: (item["recall"], item["precision"], item["threshold"]),
    )
    baseline = _metrics(validation_labels, validation_probabilities, 0.5)
    model._adaptshield_threshold = selected["threshold"]

    model_path.parent.mkdir(parents=True, exist_ok=True)
    joblib.dump(model, model_path)
    artifact_sha256 = hashlib.sha256(model_path.read_bytes()).hexdigest()
    metadata = {
        "artifact_format": "joblib",
        "artifact_sha256": artifact_sha256,
        "created_at": datetime.now(timezone.utc).isoformat(),
        "dataset_id": split_manifest.dataset_id,
        "dataset_version": split_manifest.dataset_version,
        "dataset_schema_version": split_manifest.schema_version,
        "split_manifest_sha256": dataset_split_manifest_sha256(split_manifest),
        "frozen_test_manifest_sha256": frozen_test_manifest_sha256(samples, split_manifest),
        "train_sample_count": len(train_samples),
        "validation_sample_count": len(validation_samples),
        "frozen_test_sample_count": len(frozen_samples),
        "train_sample_hashes": {
            sample.sample_id: dataset_sample_sha256(sample) for sample in train_samples
        },
        "validation_sample_hashes": {
            sample.sample_id: dataset_sample_sha256(sample) for sample in validation_samples
        },
        "training_policy": "D-019 eligible samples; train groups only",
        "threshold_selection": (
            "maximum validation recall subject to the configured false-positive-rate budget; "
            "then precision; then higher threshold"
        ),
        "selected_validation_metrics": selected,
        "validation_metrics_at_0_5": baseline,
        "max_validation_false_positive_rate": max_validation_false_positive_rate,
        "frozen_test_evaluated": False,
        "live_model_replaced": False,
    }
    destination = metadata_path or model_path.with_suffix(".manifest.json")
    destination.parent.mkdir(parents=True, exist_ok=True)
    destination.write_text(json.dumps(metadata, indent=2, sort_keys=True) + "\n", encoding="utf-8")

    return {
        "model_path": str(model_path),
        "metadata_path": str(destination),
        "artifact_sha256": artifact_sha256,
        "train_examples": len(train_samples),
        "validation_examples": len(validation_samples),
        "frozen_test_examples": len(frozen_samples),
        "selected_validation_metrics": selected,
        "validation_metrics_at_0_5": baseline,
        "max_validation_false_positive_rate": max_validation_false_positive_rate,
        "frozen_test_evaluated": False,
        "live_model_replaced": False,
        "network_required": False,
    }
