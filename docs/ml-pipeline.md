# Machine Learning Pipeline & Measured Evaluation

## Supported Public Datasets

`machine_learning/preprocessing/datasets.py` provides schema validation and column normalization for:
1. **CICIDS2017**
2. **UNSW-NB15**
3. **NSL-KDD**
4. **CIC-DDoS2019**
5. **TON_IoT**

A deterministic synthetic benchmark generator (`generate_synthetic_network_dataset`) is also included for offline verification without requiring multi-gigabyte external dataset downloads.

## Leak-Free Preprocessing (`machine_learning/preprocessing/pipeline.py`)

1. Column normalization & protocol encoding
2. Infinity replacement & duplicate removal
3. Median imputation for missing numeric values
4. Engineered flow features (`bytes_per_packet`, `byte_ratio`, `packets_per_second`)
5. **Train/test stratified split performed BEFORE `StandardScaler` fitting and `SMOTE` resampling** to prevent data leakage

## Measured Baseline Evaluation (600-sample Synthetic Benchmark, 25% Holdout Test)

Observed output from `python scripts/train_baselines.py`:

| Task | Algorithm | Accuracy | F1-Score | FPR | Inference Latency (ms/sample) |
|---|---|---:|---:|---:|---:|
| Intrusion | Random Forest | 1.0000 | 1.0000 | 0.0000 | 0.3766 |
| Intrusion | Decision Tree | 1.0000 | 1.0000 | 0.0000 | 0.0075 |
| Intrusion | XGBoost | 1.0000 | 1.0000 | 0.0000 | 0.2296 |
| Intrusion | SVM (RBF Calibrated) | 0.9867 | 0.9851 | 0.0000 | 0.2220 |
| Intrusion | Logistic Regression | 0.9600 | 0.9552 | 0.0244 | 0.0120 |
| Intrusion | TensorFlow ANN | 0.9267 | 0.9120 | 0.0000 | 3.6448 |
| Anomaly | Isolation Forest | 0.8667 | 0.8718 | 0.2439 | 0.1786 |
| Anomaly | Statistical Z-Score/MAD | 0.6533 | 0.7234 | 0.6341 | 0.0016 |
| Anomaly | TensorFlow Autoencoder | 0.6667 | 0.4186 | 0.0000 | 2.0422 |

> **Note**: High scores on the synthetic benchmark reflect class separability of synthetic flow distributions; real-world enterprise traffic should be evaluated on authorized site-specific captures.

## Explainable AI (`machine_learning/explainability/explainer.py`)

- **SHAP**: `TreeExplainer` for tree ensembles and `KernelExplainer` for general classifiers.
- **LIME**: `LimeTabularExplainer` local surrogate weights.
- Outputs feature attributions, confidence scores, top contributing risk factors, and documented model limitations.

## Known Limitations

- Benchmark metrics above are measured on synthetic data until a real CICIDS2017/UNSW-NB15/NSL-KDD/CIC-DDoS2019/TON_IoT CSV is uploaded.
- Phishing analysis uses offline lexical/structural heuristics only (does not follow redirects or inspect rendered pages).
- Malware classification operates solely on pre-extracted static metadata features (no binary disassembly or dynamic sandboxing).
