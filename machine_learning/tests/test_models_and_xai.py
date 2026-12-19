"""Tests for all 8 ML/DL models, evaluation metrics, registry, and SHAP/LIME XAI."""
from machine_learning.evaluation.metrics import select_best_model_entry
from machine_learning.explainability.explainer import explain_prediction
from machine_learning.inference.registry import (
    list_model_manifests,
    predict_records,
    save_model_artifact,
)
from machine_learning.preprocessing.datasets import generate_synthetic_network_dataset
from machine_learning.preprocessing.pipeline import prepare_train_test_data
from machine_learning.training.anomaly import train_and_evaluate_anomaly_models
from machine_learning.training.supervised import train_and_evaluate_supervised


def test_all_eight_algorithms_and_xai(tmp_path):
    df = generate_synthetic_network_dataset(n_samples=320, seed=42)
    split = prepare_train_test_data(df, test_size=0.25, random_state=42)

    supervised = train_and_evaluate_supervised(split)
    assert set(supervised.keys()) == {
        "random_forest",
        "logistic_regression",
        "decision_tree",
        "svm",
        "xgboost",
        "ann",
    }

    anomaly = train_and_evaluate_anomaly_models(split)
    assert {"isolation_forest", "autoencoder", "statistical_zscore"}.issubset(anomaly.keys())

    # Verify real measured metrics exist for every model
    manifests = []
    for algo_name, bundle in {**supervised, **anomaly}.items():
        m = bundle["metrics"]
        assert 0.0 <= m["accuracy"] <= 1.0
        assert 0.0 <= m["f1_score"] <= 1.0
        assert "confusion_matrix" in m
        assert m["inference_latency_ms"] >= 0.0
        manifest = save_model_artifact(
            name=f"cybershield_{algo_name}",
            version="v1",
            algorithm=algo_name,
            model=bundle["model"],
            scaler=split.scaler,
            metrics=m,
            dataset_name="SYNTHETIC_BENCHMARK",
            models_dir=tmp_path,
            background_sample=split.X_train[:60],
        )
        manifests.append(manifest)

    listed = list_model_manifests(tmp_path)
    assert len(listed) == 9
    best = select_best_model_entry(listed)
    assert best is not None

    # Test inference & SHAP + LIME explanation on suspicious DoS-like record
    sample = {
        "duration": 0.3,
        "protocol_type": "TCP",
        "src_bytes": 72000,
        "dst_bytes": 100,
        "packet_count": 1100,
        "failed_logins": 0,
        "syn_flag_count": 480,
        "ack_flag_count": 2,
        "dst_port": 80,
    }
    preds = predict_records(best["artifact_path"], [sample])
    assert len(preds) == 1
    assert preds[0]["prediction"] in {"THREAT", "NORMAL"}

    exp = explain_prediction(best["artifact_path"], sample, method="both")
    assert exp["shap_attributions"] is not None
    assert exp["lime_attributions"] is not None
    assert len(exp["contributing_risk_factors"]) > 0
    assert len(exp["model_limitations"]) > 0
