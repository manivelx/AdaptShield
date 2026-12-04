"""Versioned, provenance-aware dataset schemas for AdaptShield."""

from adaptshield.datasets.agentic import (
    AGENTIC_DATASET,
    AGENTIC_EXPECTED_ROWS,
    AGENTIC_FILE_SHA256,
    AGENTIC_FILES,
    AGENTIC_LICENSE,
    AGENTIC_REVISION,
    AgenticCandidate,
    adapt_agentic_rows,
    verify_agentic_file,
)
from adaptshield.datasets.schema import (
    DATASET_SCHEMA_VERSION,
    DatasetGeneration,
    DatasetLineage,
    DatasetProvenance,
    DatasetReview,
    DatasetSample,
    DatasetTurn,
)
from adaptshield.datasets.splits import (
    DatasetSplitManifest,
    build_group_stratified_manifest,
    dataset_sample_sha256,
    dataset_split_manifest_sha256,
    frozen_test_manifest_sha256,
    validate_dataset_split,
)

__all__ = [
    "AGENTIC_DATASET",
    "AGENTIC_EXPECTED_ROWS",
    "AGENTIC_FILE_SHA256",
    "AGENTIC_FILES",
    "AGENTIC_LICENSE",
    "AGENTIC_REVISION",
    "AgenticCandidate",
    "adapt_agentic_rows",
    "verify_agentic_file",
    "DATASET_SCHEMA_VERSION",
    "DatasetGeneration",
    "DatasetLineage",
    "DatasetProvenance",
    "DatasetReview",
    "DatasetSample",
    "DatasetTurn",
    "DatasetSplitManifest",
    "build_group_stratified_manifest",
    "dataset_sample_sha256",
    "dataset_split_manifest_sha256",
    "frozen_test_manifest_sha256",
    "validate_dataset_split",
]
