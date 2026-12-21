"""Validation test for NSL-KDD sample dataset fixture."""
from pathlib import Path
import pandas as pd
from machine_learning.preprocessing.datasets import map_to_canonical_columns, validate_dataset_schema


def test_nsl_kdd_sample_schema_and_mapping():
    path = Path(__file__).resolve().parents[2] / "datasets" / "samples" / "nsl_kdd_sample.csv"
    df = pd.read_csv(path)
    report = validate_dataset_schema(df, "NSL-KDD")
    assert report["valid"] is True
    assert report["detected_schema"] == "NSL-KDD"
    canonical = map_to_canonical_columns(df, "NSL-KDD")
    assert canonical["failed_logins"].max() == 11
