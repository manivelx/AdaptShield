"""Evaluation-only data models and integrity helpers.

These types are deliberately separate from training dataset admission and splitting.
"""

from adaptshield.evaluation.horizon import (
    HORIZON_DATASET,
    HORIZON_EXPECTED_HEADLINE_ROWS,
    HORIZON_PUBLIC_FILE,
    HORIZON_PUBLIC_SHA256,
    HORIZON_REVISION,
    HorizonCandidate,
    adapt_horizon_rows,
    verify_horizon_public_file,
)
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
    "HORIZON_DATASET",
    "HORIZON_EXPECTED_HEADLINE_ROWS",
    "HORIZON_PUBLIC_FILE",
    "HORIZON_PUBLIC_SHA256",
    "HORIZON_REVISION",
    "HorizonCandidate",
    "adapt_horizon_rows",
    "verify_horizon_public_file",
    "EvaluationCase",
    "EvaluationManifest",
    "EvaluationReview",
    "EvaluationTurn",
    "evaluation_case_sha256",
    "evaluation_manifest_sha256",
    "validate_evaluation_manifest",
]
