"""K-fold cross-validation comparison utility for CyberShield classifiers."""
from typing import Any, Dict, List
import numpy as np
from sklearn.model_selection import StratifiedKFold, cross_validate
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler

from machine_learning.preprocessing.datasets import CANONICAL_FEATURES, map_to_canonical_columns
from machine_learning.preprocessing.pipeline import encode_binary_labels, engineer_features
from machine_learning.training.supervised import SUPERVISED_BUILDERS


def run_cross_validation_comparison(
    raw_df,
    algorithms: List[str] | None = None,
    n_splits: int = 3,
    random_state: int = 42,
) -> List[Dict[str, Any]]:
    """Evaluate selected classifiers via leak-free StratifiedKFold pipelines."""
    canonical = map_to_canonical_columns(raw_df)
    engineered = engineer_features(canonical)
    X = engineered[CANONICAL_FEATURES].to_numpy(dtype=float)
    y = encode_binary_labels(engineered["label"])

    cv = StratifiedKFold(n_splits=n_splits, shuffle=True, random_state=random_state)
    selected = algorithms or ["random_forest", "logistic_regression", "decision_tree", "xgboost"]
    summary: List[Dict[str, Any]] = []

    for algo in selected:
        est = SUPERVISED_BUILDERS[algo](random_state)
        pipe = make_pipeline(StandardScaler(), est)
        scores = cross_validate(
            pipe,
            X,
            y,
            cv=cv,
            scoring=("accuracy", "precision", "recall", "f1"),
            n_jobs=1,
        )
        summary.append(
            {
                "algorithm": algo,
                "cv_folds": n_splits,
                "mean_accuracy": round(float(np.mean(scores["test_accuracy"])), 4),
                "mean_precision": round(float(np.mean(scores["test_precision"])), 4),
                "mean_recall": round(float(np.mean(scores["test_recall"])), 4),
                "mean_f1": round(float(np.mean(scores["test_f1"])), 4),
            }
        )
    summary.sort(key=lambda r: r["mean_f1"], reverse=True)
    return summary
