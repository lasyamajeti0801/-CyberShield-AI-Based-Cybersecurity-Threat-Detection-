"""Leak-free preprocessing pipeline: cleaning, feature engineering, split-first scaling & SMOTE."""
from dataclasses import dataclass
from typing import Dict, List, Tuple
import numpy as np
import pandas as pd
from imblearn.over_sampling import SMOTE
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import StandardScaler
from .datasets import CANONICAL_FEATURES, map_to_canonical_columns

PROTOCOL_MAP: Dict[str, int] = {
    "TCP": 1,
    "UDP": 2,
    "ICMP": 3,
    "HTTP": 4,
    "HTTPS": 5,
    "SSH": 6,
    "DNS": 7,
}


@dataclass
class PreprocessedSplit:
    X_train: np.ndarray
    X_test: np.ndarray
    y_train: np.ndarray
    y_test: np.ndarray
    scaler: StandardScaler
    feature_names: List[str]
    stats: Dict[str, int]


def engineer_features(df: pd.DataFrame) -> pd.DataFrame:
    """Clean missing/duplicate rows and engineer defensive network flow features."""
    cleaned = df.copy()
    cleaned = cleaned.replace([np.inf, -np.inf], np.nan)
    cleaned = cleaned.drop_duplicates()

    # Encode protocol safely
    proto_series = cleaned["protocol_type"].astype(str).str.upper().str.strip()
    cleaned["protocol_type"] = proto_series.map(lambda p: PROTOCOL_MAP.get(p, 0))

    numeric_cols = [
        "duration",
        "protocol_type",
        "src_bytes",
        "dst_bytes",
        "packet_count",
        "failed_logins",
        "syn_flag_count",
        "ack_flag_count",
        "dst_port",
    ]
    for col in numeric_cols:
        cleaned[col] = pd.to_numeric(cleaned[col], errors="coerce")
        median_val = cleaned[col].median()
        cleaned[col] = cleaned[col].fillna(0.0 if pd.isna(median_val) else median_val)

    # Engineered defensive features
    pkt_safe = np.maximum(cleaned["packet_count"].values, 1.0)
    dur_safe = np.maximum(cleaned["duration"].values, 0.001)
    dst_safe = np.maximum(cleaned["dst_bytes"].values, 1.0)

    cleaned["bytes_per_packet"] = (cleaned["src_bytes"] + cleaned["dst_bytes"]) / pkt_safe
    cleaned["byte_ratio"] = cleaned["src_bytes"] / dst_safe
    cleaned["packets_per_second"] = cleaned["packet_count"] / dur_safe

    return cleaned


def encode_binary_labels(series: pd.Series) -> np.ndarray:
    """Map multi-label or string labels into 0 (NORMAL/BENIGN) and 1 (THREAT)."""
    def _is_normal(val) -> int:
        s = str(val).strip().upper()
        if s in {"0", "NORMAL", "BENIGN", "SAFE", "CLEAN"}:
            return 0
        return 1

    return series.map(_is_normal).to_numpy(dtype=int)


def prepare_train_test_data(
    raw_df: pd.DataFrame,
    dataset_name: str | None = None,
    test_size: float = 0.2,
    random_state: int = 42,
    apply_smote: bool = True,
) -> PreprocessedSplit:
    """
    Strictly split train and test BEFORE fitting scaler or SMOTE to prevent data leakage.
    """
    canonical = map_to_canonical_columns(raw_df, dataset_name=dataset_name)
    initial_rows = len(canonical)
    engineered = engineer_features(canonical)
    dedup_rows = len(engineered)

    X = engineered[CANONICAL_FEATURES].to_numpy(dtype=float)
    y = encode_binary_labels(engineered["label"])

    stratify = y if len(np.unique(y)) > 1 and np.min(np.bincount(y)) >= 2 else None
    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=test_size, random_state=random_state, stratify=stratify
    )

    # Fit scaler ONLY on training data
    scaler = StandardScaler()
    X_train_scaled = scaler.fit_transform(X_train)
    X_test_scaled = scaler.transform(X_test)

    # Handle class imbalance ONLY on training split
    smote_applied = False
    if apply_smote and len(np.unique(y_train)) > 1:
        counts = np.bincount(y_train)
        min_count = int(np.min(counts))
        if min_count >= 6 and np.max(counts) / min_count > 1.2:
            k_neighbors = min(5, min_count - 1)
            smote = SMOTE(random_state=random_state, k_neighbors=k_neighbors)
            X_train_scaled, y_train = smote.fit_resample(X_train_scaled, y_train)
            smote_applied = True

    return PreprocessedSplit(
        X_train=X_train_scaled,
        X_test=X_test_scaled,
        y_train=y_train,
        y_test=y_test,
        scaler=scaler,
        feature_names=list(CANONICAL_FEATURES),
        stats={
            "initial_rows": initial_rows,
            "deduplicated_rows": dedup_rows,
            "duplicates_removed": initial_rows - dedup_rows,
            "train_samples": int(len(X_train_scaled)),
            "test_samples": int(len(X_test_scaled)),
            "smote_applied": int(smote_applied),
        },
    )


def transform_records_for_inference(
    records: List[Dict],
    scaler: StandardScaler | None = None,
) -> Tuple[np.ndarray, pd.DataFrame]:
    """Convert raw inference records into canonical feature matrix."""
    df = pd.DataFrame(records)
    canonical = map_to_canonical_columns(df)
    # Keep row alignment for inference (do not drop duplicates here!)
    cleaned = canonical.replace([np.inf, -np.inf], np.nan)
    proto_series = cleaned["protocol_type"].astype(str).str.upper().str.strip()
    cleaned["protocol_type"] = proto_series.map(lambda p: PROTOCOL_MAP.get(p, 0))

    for col in [
        "duration",
        "protocol_type",
        "src_bytes",
        "dst_bytes",
        "packet_count",
        "failed_logins",
        "syn_flag_count",
        "ack_flag_count",
        "dst_port",
    ]:
        cleaned[col] = pd.to_numeric(cleaned[col], errors="coerce").fillna(0.0)

    pkt_safe = np.maximum(cleaned["packet_count"].values, 1.0)
    dur_safe = np.maximum(cleaned["duration"].values, 0.001)
    dst_safe = np.maximum(cleaned["dst_bytes"].values, 1.0)
    cleaned["bytes_per_packet"] = (cleaned["src_bytes"] + cleaned["dst_bytes"]) / pkt_safe
    cleaned["byte_ratio"] = cleaned["src_bytes"] / dst_safe
    cleaned["packets_per_second"] = cleaned["packet_count"] / dur_safe

    X = cleaned[CANONICAL_FEATURES].to_numpy(dtype=float)
    if scaler is not None:
        X = scaler.transform(X)
    return X, cleaned[CANONICAL_FEATURES]
