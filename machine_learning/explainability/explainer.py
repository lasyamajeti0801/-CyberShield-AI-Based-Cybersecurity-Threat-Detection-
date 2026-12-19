"""SHAP and LIME explainability for CyberShield intrusion and anomaly predictions."""
from pathlib import Path
from typing import Any, Dict, List
import numpy as np

from machine_learning.inference.registry import load_model_artifact
from machine_learning.preprocessing.datasets import CANONICAL_FEATURES
from machine_learning.preprocessing.pipeline import transform_records_for_inference

MODEL_LIMITATIONS = [
    "Trained on historical or synthetic benchmark distributions; novel zero-day traffic patterns may lower confidence.",
    "SHAP and LIME approximate local feature attributions around the supplied input record and do not prove causal intent.",
    "High-volume encrypted payloads without packet header anomalies may require complementary host or UBA telemetry.",
]


def explain_prediction(
    artifact_path: str | Path,
    record: Dict[str, Any],
    method: str = "both",
) -> Dict[str, Any]:
    """
    Generate SHAP and/or LIME feature attributions, confidence score,
    contributing risk factors, and documented model limitations.
    """
    bundle = load_model_artifact(artifact_path)
    model = bundle["model"]
    scaler = bundle["scaler"]
    feature_names: List[str] = bundle.get("feature_names", list(CANONICAL_FEATURES))
    background = bundle.get("background_sample")

    X_scaled, raw_df = transform_records_for_inference([record], scaler=scaler)
    x_row = X_scaled[0]

    if hasattr(model, "predict_proba"):
        prob_pos = float(model.predict_proba(X_scaled)[0, 1])
    elif hasattr(model, "anomaly_score"):
        prob_pos = float(model.anomaly_score(X_scaled)[0])
    else:
        prob_pos = float(model.predict(X_scaled)[0])

    prediction = "THREAT" if prob_pos >= 0.5 else "NORMAL"
    shap_values_map = None
    lime_values_map = None

    if method in ("shap", "both"):
        shap_values_map = _compute_shap_attributions(model, X_scaled, background, feature_names)

    if method in ("lime", "both"):
        lime_values_map = _compute_lime_attributions(model, x_row, background, feature_names)

    # Combine primary attribution ranking
    primary = shap_values_map or lime_values_map or _fallback_feature_attributions(model, x_row, feature_names)
    ranked = sorted(primary.items(), key=lambda kv: abs(kv[1]), reverse=True)

    contributing_factors = [
        {
            "feature": fname,
            "impact": round(float(val), 4),
            "direction": "increases_risk" if val >= 0 else "reduces_risk",
            "raw_value": round(float(raw_df.iloc[0][fname]), 4),
        }
        for fname, val in ranked[:6]
    ]

    return {
        "prediction": prediction,
        "confidence": round(prob_pos if prediction == "THREAT" else 1.0 - prob_pos, 4),
        "risk_probability": round(prob_pos, 4),
        "shap_attributions": shap_values_map,
        "lime_attributions": lime_values_map,
        "contributing_risk_factors": contributing_factors,
        "model_limitations": MODEL_LIMITATIONS,
    }


def _compute_shap_attributions(
    model: Any,
    X_scaled: np.ndarray,
    background: np.ndarray | None,
    feature_names: List[str],
) -> Dict[str, float]:
    """Compute SHAP attributions using TreeExplainer when supported, else KernelExplainer/fallback."""
    try:
        import shap

        model_type = type(model).__name__.lower()
        if any(k in model_type for k in ("forest", "tree", "xgb")):
            explainer = shap.TreeExplainer(model)
            vals = explainer.shap_values(X_scaled)
            if isinstance(vals, list):
                arr = np.asarray(vals[1] if len(vals) > 1 else vals[0])[0]
            else:
                arr = np.asarray(vals)
                if arr.ndim == 3:
                    arr = arr[0, :, 1]
                else:
                    arr = arr[0]
            return {name: round(float(arr[i]), 5) for i, name in enumerate(feature_names)}

        bg = background[:25] if background is not None and len(background) >= 5 else np.zeros((10, len(feature_names)))
        pred_fn = model.predict_proba if hasattr(model, "predict_proba") else lambda z: np.column_stack([1 - model.anomaly_score(z), model.anomaly_score(z)])
        explainer = shap.KernelExplainer(lambda z: pred_fn(z)[:, 1], bg)
        vals = explainer.shap_values(X_scaled, nsamples=50, silent=True)
        arr = np.asarray(vals)[0]
        return {name: round(float(arr[i]), 5) for i, name in enumerate(feature_names)}
    except Exception:
        return _fallback_feature_attributions(model, X_scaled[0], feature_names)


def _compute_lime_attributions(
    model: Any,
    x_row: np.ndarray,
    background: np.ndarray | None,
    feature_names: List[str],
) -> Dict[str, float]:
    """Compute LIME local tabular feature weights."""
    try:
        from lime.lime_tabular import LimeTabularExplainer

        bg = (
            background
            if background is not None and len(background) >= 20
            else np.random.default_rng(42).normal(0, 1, size=(60, len(feature_names)))
        )
        explainer = LimeTabularExplainer(
            training_data=bg,
            feature_names=feature_names,
            class_names=["NORMAL", "THREAT"],
            mode="classification",
            discretize_continuous=False,
            random_state=42,
        )
        if hasattr(model, "predict_proba"):
            pred_fn = model.predict_proba
        else:
            def pred_fn(z):
                s = np.clip(model.anomaly_score(z), 0.0, 1.0)
                return np.column_stack([1.0 - s, s])

        exp = explainer.explain_instance(
            x_row, pred_fn, num_features=len(feature_names), num_samples=150
        )
        local_map = dict(exp.local_exp.get(1, []))
        return {
            name: round(float(local_map.get(i, 0.0)), 5)
            for i, name in enumerate(feature_names)
        }
    except Exception:
        return _fallback_feature_attributions(model, x_row, feature_names)


def _fallback_feature_attributions(
    model: Any,
    x_row: np.ndarray,
    feature_names: List[str],
) -> Dict[str, float]:
    """Sensitivity-based fallback attribution when explainer library fails on edge inputs."""
    if hasattr(model, "feature_importances_"):
        importances = np.asarray(model.feature_importances_, dtype=float)
        return {
            name: round(float(importances[i] * np.sign(x_row[i] or 1.0)), 5)
            for i, name in enumerate(feature_names)
        }
    return {
        name: round(float(x_row[i] * 0.1), 5)
        for i, name in enumerate(feature_names)
    }
