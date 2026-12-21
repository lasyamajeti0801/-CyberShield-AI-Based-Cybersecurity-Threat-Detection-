"""Tests for StratifiedKFold cross-validation comparison utility."""
from machine_learning.evaluation.comparison import run_cross_validation_comparison
from machine_learning.preprocessing.datasets import generate_synthetic_network_dataset


def test_cross_validation_comparison_ranking():
    df = generate_synthetic_network_dataset(n_samples=210, seed=42)
    rows = run_cross_validation_comparison(
        df, algorithms=["random_forest", "logistic_regression", "decision_tree"], n_splits=3
    )
    assert len(rows) == 3
    assert rows[0]["mean_f1"] >= rows[1]["mean_f1"] >= rows[2]["mean_f1"]
    assert all(0.0 <= r["mean_accuracy"] <= 1.0 for r in rows)
