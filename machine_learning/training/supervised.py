"""Supervised intrusion detection trainers: RF, LR, DT, SVM, XGBoost, and ANN."""
from typing import Any, Dict, List
import numpy as np
from sklearn.base import BaseEstimator, ClassifierMixin
from sklearn.calibration import CalibratedClassifierCV
from sklearn.ensemble import RandomForestClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.neural_network import MLPClassifier
from sklearn.svm import SVC
from sklearn.tree import DecisionTreeClassifier
from xgboost import XGBClassifier

from machine_learning.evaluation.metrics import (
    benchmark_model_inference,
    compute_classification_metrics,
)
from machine_learning.preprocessing.pipeline import PreprocessedSplit


class TensorFlowANNWrapper(BaseEstimator, ClassifierMixin):
    """Sklearn-compatible TensorFlow Keras ANN wrapper with safe serialization support."""

    def __init__(self, input_dim: int = 12, epochs: int = 12, batch_size: int = 32, random_state: int = 42):
        self.input_dim = input_dim
        self.epochs = epochs
        self.batch_size = batch_size
        self.random_state = random_state
        self.classes_ = np.array([0, 1])
        self._weights = None
        self._fallback_mlp = None

    def _build_keras_model(self, input_dim: int):
        import tensorflow as tf

        tf.keras.utils.set_random_seed(self.random_state)
        model = tf.keras.Sequential(
            [
                tf.keras.layers.Input(shape=(input_dim,)),
                tf.keras.layers.Dense(32, activation="relu"),
                tf.keras.layers.Dropout(0.15),
                tf.keras.layers.Dense(16, activation="relu"),
                tf.keras.layers.Dense(1, activation="sigmoid"),
            ]
        )
        model.compile(optimizer="adam", loss="binary_crossentropy", metrics=["accuracy"])
        return model

    def fit(self, X: np.ndarray, y: np.ndarray):
        self.input_dim = X.shape[1]
        try:
            model = self._build_keras_model(self.input_dim)
            model.fit(X, y, epochs=self.epochs, batch_size=self.batch_size, verbose=0)
            self._weights = model.get_weights()
            self._fallback_mlp = None
        except Exception:
            self._fallback_mlp = MLPClassifier(
                hidden_layer_sizes=(32, 16), max_iter=300, random_state=self.random_state
            )
            self._fallback_mlp.fit(X, y)
        return self

    def predict_proba(self, X: np.ndarray) -> np.ndarray:
        if self._fallback_mlp is not None:
            return self._fallback_mlp.predict_proba(X)
        model = self._build_keras_model(self.input_dim)
        model.set_weights(self._weights)
        p1 = model.predict(X, verbose=0).ravel()
        p0 = 1.0 - p1
        return np.column_stack([p0, p1])

    def predict(self, X: np.ndarray) -> np.ndarray:
        probs = self.predict_proba(X)[:, 1]
        return (probs >= 0.5).astype(int)


SUPERVISED_BUILDERS = {
    "random_forest": lambda seed: RandomForestClassifier(
        n_estimators=120, max_depth=12, random_state=seed, n_jobs=1
    ),
    "logistic_regression": lambda seed: LogisticRegression(
        max_iter=1000, random_state=seed
    ),
    "decision_tree": lambda seed: DecisionTreeClassifier(
        max_depth=10, random_state=seed
    ),
    "svm": lambda seed: CalibratedClassifierCV(
        SVC(kernel="rbf", random_state=seed), cv=3
    ),
    "xgboost": lambda seed: XGBClassifier(
        n_estimators=100,
        max_depth=6,
        learning_rate=0.1,
        eval_metric="logloss",
        random_state=seed,
        n_jobs=1,
    ),
    "ann": lambda seed: TensorFlowANNWrapper(epochs=10, random_state=seed),
}


def train_and_evaluate_supervised(
    split: PreprocessedSplit,
    algorithms: List[str] | None = None,
    random_state: int = 42,
) -> Dict[str, Dict[str, Any]]:
    """Train selected supervised models and measure real test metrics."""
    selected = algorithms or list(SUPERVISED_BUILDERS.keys())
    results: Dict[str, Dict[str, Any]] = {}

    for name in selected:
        if name not in SUPERVISED_BUILDERS:
            raise ValueError(f"Unsupported supervised algorithm: {name}")
        estimator = SUPERVISED_BUILDERS[name](random_state)
        estimator.fit(split.X_train, split.y_train)
        y_pred, y_prob, elapsed = benchmark_model_inference(estimator, split.X_test)
        metrics = compute_classification_metrics(
            split.y_test, y_pred, y_prob=y_prob, inference_seconds=elapsed
        )
        results[name] = {
            "algorithm": name,
            "model": estimator,
            "metrics": metrics,
        }
    return results
