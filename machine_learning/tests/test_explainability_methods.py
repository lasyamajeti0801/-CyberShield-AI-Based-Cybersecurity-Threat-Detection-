"""Unit tests verifying SHAP (Tree + Kernel) and LIME explainability paths."""
from machine_learning.explainability.explainer import explain_prediction
from machine_learning.inference.registry import save_model_artifact
from machine_learning.preprocessing.datasets import generate_synthetic_network_dataset
from machine_learning.preprocessing.pipeline import prepare_train_test_data
from machine_learning.training.supervised import train_and_evaluate_supervised


def test_shap_and_lime_across_tree_and_linear_models(tmp_path):
    df = generate_synthetic_network_dataset(n_samples=200, seed=31)
    split = prepare_train_test_data(df, test_size=0.25, random_state=31)
    trained = train_and_evaluate_supervised(
        split, algorithms=["random_forest", "logistic_regression"], random_state=31
    )

    sample = {
        "duration": 0.25,
        "protocol_type": "TCP",
        "src_bytes": 68000,
        "dst_bytes": 100,
        "packet_count": 950,
        "failed_logins": 0,
        "syn_flag_count": 410,
        "ack_flag_count": 2,
        "dst_port": 80,
    }

    for algo in ("random_forest", "logistic_regression"):
        manifest = save_model_artifact(
            name=f"test_{algo}",
            version="v1",
            algorithm=algo,
            model=trained[algo]["model"],
            scaler=split.scaler,
            metrics=trained[algo]["metrics"],
            dataset_name="UNIT_TEST",
            models_dir=tmp_path,
            background_sample=split.X_train[:30],
        )
        shap_only = explain_prediction(manifest["artifact_path"], sample, method="shap")
        assert shap_only["shap_attributions"] is not None
        assert shap_only["lime_attributions"] is None

        lime_only = explain_prediction(manifest["artifact_path"], sample, method="lime")
        assert lime_only["lime_attributions"] is not None
        assert lime_only["shap_attributions"] is None
