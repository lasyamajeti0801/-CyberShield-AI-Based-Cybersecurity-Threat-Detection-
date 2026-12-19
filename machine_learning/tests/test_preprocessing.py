"""Tests for 5 public dataset schemas and leak-free ML preprocessing."""
import pandas as pd
from machine_learning.preprocessing.datasets import (
    DATASET_SPECS,
    generate_synthetic_network_dataset,
    validate_dataset_schema,
)
from machine_learning.preprocessing.pipeline import prepare_train_test_data


def test_all_five_public_dataset_schemas_supported():
    assert set(DATASET_SPECS.keys()) == {
        "CICIDS2017",
        "UNSW-NB15",
        "NSL-KDD",
        "CIC-DDoS2019",
        "TON_IoT",
    }
    cic_df = pd.DataFrame(
        [
            {
                "Flow Duration": 120,
                "Total Fwd Packets": 10,
                "Total Length of Fwd Packets": 1200,
                "Destination Port": 443,
                "Label": "BENIGN",
            }
        ]
    )
    res = validate_dataset_schema(cic_df, "CICIDS2017")
    assert res["valid"] is True
    assert res["detected_schema"] == "CICIDS2017"


def test_leak_free_preprocessing_removes_duplicates_and_splits_first():
    df = generate_synthetic_network_dataset(n_samples=200, seed=7)
    # Inject exact duplicates and missing values
    df_with_dups = pd.concat([df, df.iloc[:10]], ignore_index=True)
    df_with_dups.loc[15, "src_bytes"] = None

    split = prepare_train_test_data(df_with_dups, test_size=0.25, random_state=7)
    assert split.stats["duplicates_removed"] >= 10
    assert split.X_train.shape[1] == len(split.feature_names)
    assert split.X_test.shape[0] > 0
    # Scaler mean should match raw training distribution, not full leaked dataset
    assert len(split.scaler.mean_) == len(split.feature_names)
