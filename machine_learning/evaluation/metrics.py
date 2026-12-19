"""Measured evaluation metrics for CyberShield intrusion and anomaly models."""
import time
from typing import Any, Dict, List
import numpy as np
from sklearn.metrics import (
    accuracy_score,
    confusion_matrix,
    f1_score,
    precision_score,
    recall_score,
    roc_auc_score,
)


def compute_classification_metrics(
    y_true: np.ndarray,
    y_pred: np.ndarray,
    y_prob: np.ndarray | None = None,
    inference_seconds: float = 0.0,
) -> Dict[str, Any]:
    """Compute real measured classification and latency metrics without fabrication."""
    cm = confusion_matrix(y_true, y_pred, labels=[0, 1])
    tn, fp, fn, tp = [int(x) for x in cm.ravel()]
    fpr = float(fp / (fp + tn)) if (fp + tn) > 0 else 0.0

    roc_auc: float | None = None
    if y_prob is not None and len(np.unique(y_true)) > 1:
        try:
            roc_auc = round(float(roc_auc_score(y_true, y_prob)), 4)
        except Exception:
            roc_auc = None

    n_samples = max(len(y_true), 1)
    latency_ms = round((inference_seconds / n_samples) * 1000.0, 4)

    return {
        "accuracy": round(float(accuracy_score(y_true, y_pred)), 4),
        "precision": round(float(precision_score(y_true, y_pred, zero_division=0)), 4),
        "recall": round(float(recall_score(y_true, y_pred, zero_division=0)), 4),
        "f1_score": round(float(f1_score(y_true, y_pred, zero_division=0)), 4),
        "roc_auc": roc_auc,
        "false_positive_rate": round(fpr, 4),
        "confusion_matrix": {"tn": tn, "fp": fp, "fn": fn, "tp": tp},
        "inference_latency_ms": latency_ms,
        "evaluated_samples": int(len(y_true)),
    }


def benchmark_model_inference(model: Any, X_test: np.ndarray) -> tuple[np.ndarray, np.ndarray, float]:
    """Measure wall-clock inference time and return predictions + positive probabilities."""
    start = time.perf_counter()
    y_pred = model.predict(X_test)
    if hasattr(model, "predict_proba"):
        probs = model.predict_proba(X_test)
        y_prob = probs[:, 1] if probs.ndim == 2 and probs.shape[1] > 1 else probs.ravel()
    elif hasattr(model, "decision_function"):
        scores = model.decision_function(X_test)
        y_prob = 1.0 / (1.0 + np.exp(-np.clip(scores, -20, 20)))
    else:
        y_prob = y_pred.astype(float)
    elapsed = time.perf_counter() - start
    return np.asarray(y_pred, dtype=int), np.asarray(y_prob, dtype=float), elapsed


def select_best_model_entry(entries: List[Dict[str, Any]]) -> Dict[str, Any] | None:
    """Select the highest-performing model based on measured F1-score, ROC-AUC, and low FPR."""
    if not entries:
        return None
    return max(
        entries,
        key=lambda e: (
            e.get("metrics", {}).get("f1_score", 0.0),
            e.get("metrics", {}).get("roc_auc") or 0.0,
            -e.get("metrics", {}).get("false_positive_rate", 1.0),
        ),
    )
