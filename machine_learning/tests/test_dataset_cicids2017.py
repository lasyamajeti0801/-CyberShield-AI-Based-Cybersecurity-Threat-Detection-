"""Validation test for CICIDS2017 sample dataset fixture."""
from pathlib import Path
import pandas as pd
from machine_learning.preprocessing.datasets import map_to_canonical_columns, validate_dataset_schema


def test_cicids2017_sample_schema_and_mapping():
    path = Path(__file__).resolve().parents[2] / "datasets" / "samples" / "cicids2017_sample.csv"
    df = pd.read_csv(path)
    report = validate_dataset_schema(df, "CICIDS2017")
    assert report["valid"] is True
    assert report["detected_schema"] == "CICIDS2017"
    canonical = map_to_canonical_columns(df, "CICIDS2017")
    assert {"duration", "src_bytes", "dst_bytes", "packet_count", "label"}.issubset(canonical.columns)
