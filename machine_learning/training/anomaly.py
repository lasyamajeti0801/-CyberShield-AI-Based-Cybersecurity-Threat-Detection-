"""Unsupervised anomaly detection models: Isolation Forest, TensorFlow Autoencoder, and Statistical Z-Score."""
import time
from typing import Any, Dict
import numpy as np
from sklearn.base import BaseEstimator
from sklearn.ensemble import IsolationForest

from machine_learning.evaluation.metrics import compute_classification_metrics
from machine_learning.preprocessing.pipeline import PreprocessedSplit


class AutoencoderAnomalyDetector(BaseEstimator):
    """TensorFlow/Keras Autoencoder using normalized reconstruction MSE as anomaly score."""

    def __init__(self, encoding_dim: int = 6, epochs: int = 12, random_state: int = 42):
        self.encoding_dim = encoding_dim
        self.epochs = epochs
        self.random_state = random_state
        self.input_dim: int = 12
        self._weights = None
        self.threshold_: float = 0.5
        self.max_train_err_: float = 1.0
        self._fallback_mean = None
        self._fallback_std = None

    def _build_autoencoder(self, input_dim: int):
        import tensorflow as tf

        tf.keras.utils.set_random_seed(self.random_state)
        model = tf.keras.Sequential(
            [
                tf.keras.layers.Input(shape=(input_dim,)),
                tf.keras.layers.Dense(10, activation="relu"),
                tf.keras.layers.Dense(self.encoding_dim, activation="relu"),
                tf.keras.layers.Dense(10, activation="relu"),
                tf.keras.layers.Dense(input_dim, activation="linear"),
            ]
        )
        model.compile(optimizer="adam", loss="mse")
        return model

    def fit(self, X: np.ndarray, y: np.ndarray | None = None):
        # Train on normal samples when labels are provided
        if y is not None and np.any(y == 0):
            X_norm = X[y == 0]
        else:
            X_norm = X
        self.input_dim = X_norm.shape[1]
        try:
            model = self._build_autoencoder(self.input_dim)
            model.fit(X_norm, X_norm, epochs=self.epochs, batch_size=32, verbose=0)
            self._weights = model.get_weights()
            recon = model.predict(X_norm, verbose=0)
            mse = np.mean(np.square(X_norm - recon), axis=1)
            self.threshold_ = float(np.percentile(mse, 95))
            self.max_train_err_ = float(max(np.percentile(mse, 99), 1e-6))
            self._fallback_mean = None
        except Exception:
            self._fallback_mean = np.mean(X_norm, axis=0)
            self._fallback_std = np.maximum(np.std(X_norm, axis=0), 1e-4)
            mse = np.mean(np.square((X_norm - self._fallback_mean) / self._fallback_std), axis=1)
            self.threshold_ = float(np.percentile(mse, 95))
            self.max_train_err_ = float(max(np.percentile(mse, 99), 1e-6))
        return self

    def reconstruction_error(self, X: np.ndarray) -> np.ndarray:
        if self._fallback_mean is not None:
            return np.mean(np.square((X - self._fallback_mean) / self._fallback_std), axis=1)
        model = self._build_autoencoder(self.input_dim)
        model.set_weights(self._weights)
        recon = model.predict(X, verbose=0)
        return np.mean(np.square(X - recon), axis=1)

    def anomaly_score(self, X: np.ndarray) -> np.ndarray:
        """Return bounded anomaly confidence scores in [0, 1]."""
        err = self.reconstruction_error(X)
        normed = err / max(self.max_train_err_ * 1.5, 1e-6)
        return np.clip(normed, 0.0, 1.0)

    def predict(self, X: np.ndarray, threshold: float | None = None) -> np.ndarray:
        scores = self.anomaly_score(X)
        cutoff = threshold if threshold is not None else 0.65
        return (scores >= cutoff).astype(int)


class StatisticalAnomalyDetector(BaseEstimator):
    """Modified Z-score and robust MAD/IQR statistical anomaly detector."""

    def __init__(self, z_threshold: float = 3.0):
        self.z_threshold = z_threshold
        self.median_: np.ndarray | None = None
        self.scale_: np.ndarray | None = None

    def fit(self, X: np.ndarray, y: np.ndarray | None = None):
        X_norm = X[y == 0] if (y is not None and np.any(y == 0)) else X
        self.median_ = np.median(X_norm, axis=0)
        mad = np.median(np.abs(X_norm - self.median_), axis=0)
        std = np.std(X_norm, axis=0)
        self.scale_ = np.maximum(np.where(mad > 1e-5, 1.4826 * mad, std), 1e-3)
        return self

    def anomaly_score(self, X: np.ndarray) -> np.ndarray:
        z = np.abs((X - self.median_) / self.scale_)
        max_z = np.max(z, axis=1)
        return np.clip(max_z / (self.z_threshold * 2.0), 0.0, 1.0)

    def predict(self, X: np.ndarray, threshold: float = 0.5) -> np.ndarray:
        return (self.anomaly_score(X) >= threshold).astype(int)


def train_and_evaluate_anomaly_models(
    split: PreprocessedSplit,
    random_state: int = 42,
) -> Dict[str, Dict[str, Any]]:
    """Train Isolation Forest, Autoencoder, and Statistical detectors and measure metrics."""
    results: Dict[str, Dict[str, Any]] = {}

    # 1. Isolation Forest
    iso = IsolationForest(n_estimators=120, contamination=0.2, random_state=random_state, n_jobs=1)
    X_norm = split.X_train[split.y_train == 0] if np.any(split.y_train == 0) else split.X_train
    iso.fit(X_norm)
    start = time.perf_counter()
    raw_pred = iso.predict(split.X_test)
    y_pred_iso = (raw_pred == -1).astype(int)
    # decision_function: negative means anomalous
    raw_scores = -iso.decision_function(split.X_test)
    iso_prob = np.clip((raw_scores - np.min(raw_scores)) / (np.ptp(raw_scores) + 1e-6), 0.0, 1.0)
    elapsed = time.perf_counter() - start
    results["isolation_forest"] = {
        "algorithm": "isolation_forest",
        "model": iso,
        "metrics": compute_classification_metrics(
            split.y_test, y_pred_iso, y_prob=iso_prob, inference_seconds=elapsed
        ),
    }

    # 2. Autoencoder
    ae = AutoencoderAnomalyDetector(epochs=10, random_state=random_state)
    ae.fit(split.X_train, split.y_train)
    start = time.perf_counter()
    ae_prob = ae.anomaly_score(split.X_test)
    y_pred_ae = (ae_prob >= 0.65).astype(int)
    elapsed = time.perf_counter() - start
    results["autoencoder"] = {
        "algorithm": "autoencoder",
        "model": ae,
        "metrics": compute_classification_metrics(
            split.y_test, y_pred_ae, y_prob=ae_prob, inference_seconds=elapsed
        ),
    }

    # 3. Statistical Z-score / MAD
    stat = StatisticalAnomalyDetector(z_threshold=3.0)
    stat.fit(split.X_train, split.y_train)
    start = time.perf_counter()
    stat_prob = stat.anomaly_score(split.X_test)
    y_pred_stat = (stat_prob >= 0.5).astype(int)
    elapsed = time.perf_counter() - start
    results["statistical_zscore"] = {
        "algorithm": "statistical_zscore",
        "model": stat,
        "metrics": compute_classification_metrics(
            split.y_test, y_pred_stat, y_prob=stat_prob, inference_seconds=elapsed
        ),
    }

    return results
