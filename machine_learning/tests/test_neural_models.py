"""Dedicated unit tests for TensorFlow ANN and Autoencoder wrappers."""
import numpy as np
from machine_learning.preprocessing.datasets import generate_synthetic_network_dataset
from machine_learning.preprocessing.pipeline import prepare_train_test_data
from machine_learning.training.anomaly import AutoencoderAnomalyDetector
from machine_learning.training.supervised import TensorFlowANNWrapper


def test_tensorflow_ann_and_autoencoder_wrappers():
    df = generate_synthetic_network_dataset(n_samples=200, seed=19)
    split = prepare_train_test_data(df, test_size=0.25, random_state=19)

    ann = TensorFlowANNWrapper(epochs=4, random_state=19)
    ann.fit(split.X_train, split.y_train)
    probs = ann.predict_proba(split.X_test)
    assert probs.shape == (len(split.X_test), 2)
    assert np.allclose(probs.sum(axis=1), 1.0, atol=1e-4)

    ae = AutoencoderAnomalyDetector(epochs=4, random_state=19)
    ae.fit(split.X_train, split.y_train)
    scores = ae.anomaly_score(split.X_test)
    assert scores.shape == (len(split.X_test),)
    assert np.all((scores >= 0.0) & (scores <= 1.0))
