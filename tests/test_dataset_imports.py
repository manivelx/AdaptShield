from __future__ import annotations

import subprocess
import sys


def test_dataset_schema_and_split_validation_do_not_import_sklearn() -> None:
    script = """
import sys
from adaptshield.datasets.schema import DatasetSample
assert "sklearn" not in sys.modules
from adaptshield.datasets.splits import DatasetSplitManifest
assert "sklearn" not in sys.modules
"""
    subprocess.run([sys.executable, "-c", script], check=True)
