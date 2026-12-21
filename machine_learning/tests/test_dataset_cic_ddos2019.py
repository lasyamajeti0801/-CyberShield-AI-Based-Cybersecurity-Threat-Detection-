"""Validation test for CIC-DDoS2019 sample dataset fixture."""
from pathlib import Path
import pandas as pd
from machine_learning.preprocessing.datasets import map_to_canonical_columns, validate_dataset_schema


def test_cic_ddos2019_sample_schema_and_mapping():
    path = Path(__file__).resolve().parents[2] / "datasets" / "samples" / "cic_ddos2019_sample.csv"
    df = pd.read_csv(path)
    report = validate_dataset_schema(df, "CIC-DDoS2019")
    assert report["valid"] is True
    assert report["detected_schema"] == "CIC-DDoS2019"
    canonical = map_to_canonical_columns(df, "CIC-DDoS2019")
    assert canonical["packet_count"].max() == 1500
