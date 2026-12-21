"""Validation test for UNSW-NB15 sample dataset fixture."""
from pathlib import Path
import pandas as pd
from machine_learning.preprocessing.datasets import map_to_canonical_columns, validate_dataset_schema


def test_unsw_nb15_sample_schema_and_mapping():
    path = Path(__file__).resolve().parents[2] / "datasets" / "samples" / "unsw_nb15_sample.csv"
    df = pd.read_csv(path)
    report = validate_dataset_schema(df, "UNSW-NB15")
    assert report["valid"] is True
    assert report["detected_schema"] == "UNSW-NB15"
    canonical = map_to_canonical_columns(df, "UNSW-NB15")
    assert len(canonical) == 5
    assert "src_bytes" in canonical.columns
