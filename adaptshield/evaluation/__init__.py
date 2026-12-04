"""Evaluation-only data models and integrity helpers.

These types are deliberately separate from training dataset admission and splitting.
"""

from adaptshield.evaluation.manifest import (
    evaluation_case_sha256,
    evaluation_manifest_sha256,
    validate_evaluation_manifest,
)
from adaptshield.evaluation.schema import (
    EvaluationCase,
    EvaluationManifest,
    EvaluationReview,
    EvaluationTurn,
)

__all__ = [
    "EvaluationCase",
    "EvaluationManifest",
    "EvaluationReview",
    "EvaluationTurn",
    "evaluation_case_sha256",
    "evaluation_manifest_sha256",
    "validate_evaluation_manifest",
]
