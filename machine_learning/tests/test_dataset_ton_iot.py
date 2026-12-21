"""Validation test for TON_IoT sample dataset fixture."""
from pathlib import Path
import pandas as pd
from machine_learning.preprocessing.datasets import map_to_canonical_columns, validate_dataset_schema


def test_ton_iot_sample_schema_and_mapping():
    path = Path(__file__).resolve().parents[2] / "datasets" / "samples" / "ton_iot_sample.csv"
    df = pd.read_csv(path)
    report = validate_dataset_schema(df, "TON_IoT")
    assert report["valid"] is True
    assert report["detected_schema"] == "TON_IoT"
    canonical = map_to_canonical_columns(df, "TON_IoT")
    assert canonical["dst_port"].iloc[0] == 1883
