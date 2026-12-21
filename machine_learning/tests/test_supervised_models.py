"""Dedicated unit tests for classical supervised intrusion models."""
from machine_learning.preprocessing.datasets import generate_synthetic_network_dataset
from machine_learning.preprocessing.pipeline import prepare_train_test_data
from machine_learning.training.supervised import train_and_evaluate_supervised


def test_classical_supervised_models_metrics():
    df = generate_synthetic_network_dataset(n_samples=240, seed=11)
    split = prepare_train_test_data(df, test_size=0.25, random_state=11)
    algos = ["random_forest", "logistic_regression", "decision_tree", "svm", "xgboost"]
    res = train_and_evaluate_supervised(split, algorithms=algos, random_state=11)
    assert set(res.keys()) == set(algos)
    for algo in algos:
        m = res[algo]["metrics"]
        assert m["evaluated_samples"] == len(split.y_test)
        assert 0.5 <= m["f1_score"] <= 1.0
        assert m["roc_auc"] is not None
