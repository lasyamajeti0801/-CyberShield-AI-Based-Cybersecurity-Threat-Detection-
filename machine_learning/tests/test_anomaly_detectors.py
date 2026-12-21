"""Dedicated unit tests for Isolation Forest and Statistical Z-Score/MAD detectors."""
import numpy as np
from machine_learning.preprocessing.datasets import generate_synthetic_network_dataset
from machine_learning.preprocessing.pipeline import prepare_train_test_data
from machine_learning.training.anomaly import (
    StatisticalAnomalyDetector,
    train_and_evaluate_anomaly_models,
)


def test_isolation_forest_and_statistical_detectors():
    df = generate_synthetic_network_dataset(n_samples=200, seed=23)
    split = prepare_train_test_data(df, test_size=0.25, random_state=23)

    stat = StatisticalAnomalyDetector(z_threshold=2.5)
    stat.fit(split.X_train, split.y_train)
    scores = stat.anomaly_score(split.X_test)
    assert scores.shape == (len(split.X_test),)
    assert np.all((scores >= 0.0) & (scores <= 1.0))

    bundle = train_and_evaluate_anomaly_models(split, random_state=23)
    assert "isolation_forest" in bundle
    assert "statistical_zscore" in bundle
    assert bundle["isolation_forest"]["metrics"]["evaluated_samples"] == len(split.y_test)
