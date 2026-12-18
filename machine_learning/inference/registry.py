"""Model artifact registry, versioning, loading, and inference scoring."""
import json
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Dict, List
import joblib
import numpy as np

from machine_learning.preprocessing.datasets import CANONICAL_FEATURES
from machine_learning.preprocessing.pipeline import transform_records_for_inference

DEFAULT_MODELS_DIR = Path(__file__).resolve().parent.parent / "models"


def save_model_artifact(
    *,
    name: str,
    version: str,
    algorithm: str,
    model: Any,
    scaler: Any,
    metrics: Dict[str, Any],
    dataset_name: str,
    models_dir: Path | None = None,
    background_sample: np.ndarray | None = None,
) -> Dict[str, Any]:
    """Persist trained model, scaler, optional background matrix, and metadata manifest."""
    target_dir = Path(models_dir or DEFAULT_MODELS_DIR)
    target_dir.mkdir(parents=True, exist_ok=True)

    artifact_filename = f"{name}_{version}.joblib"
    artifact_path = target_dir / artifact_filename
    payload = {
        "model": model,
        "scaler": scaler,
        "feature_names": list(CANONICAL_FEATURES),
        "background_sample": background_sample,
    }
    joblib.dump(payload, artifact_path)

    manifest = {
        "name": name,
        "version": version,
        "algorithm": algorithm,
        "dataset_name": dataset_name,
        "artifact_path": str(artifact_path),
        "metrics": metrics,
        "feature_names": list(CANONICAL_FEATURES),
        "created_at": datetime.now(timezone.utc).isoformat(),
    }
    manifest_path = target_dir / f"{name}_{version}.json"
    manifest_path.write_text(json.dumps(manifest, indent=2), encoding="utf-8")
    return manifest


def load_model_artifact(artifact_path: str | Path) -> Dict[str, Any]:
    """Load a persisted model artifact dictionary."""
    return joblib.load(Path(artifact_path))


def list_model_manifests(models_dir: Path | None = None) -> List[Dict[str, Any]]:
    """List all saved model manifests sorted newest first."""
    target_dir = Path(models_dir or DEFAULT_MODELS_DIR)
    if not target_dir.exists():
        return []
    manifests = []
    for p in target_dir.glob("*.json"):
        try:
            manifests.append(json.loads(p.read_text(encoding="utf-8")))
        except Exception:
            continue
    manifests.sort(key=lambda m: m.get("created_at", ""), reverse=True)
    return manifests


def predict_records(
    artifact_path: str | Path,
    records: List[Dict[str, Any]],
) -> List[Dict[str, Any]]:
    """Run inference on normalized records using a persisted CyberShield model."""
    bundle = load_model_artifact(artifact_path)
    model = bundle["model"]
    scaler = bundle["scaler"]
    X_scaled, raw_df = transform_records_for_inference(records, scaler=scaler)

    if hasattr(model, "predict_proba"):
        probs = model.predict_proba(X_scaled)[:, 1]
    elif hasattr(model, "anomaly_score"):
        probs = model.anomaly_score(X_scaled)
    elif hasattr(model, "decision_function"):
        scores = -model.decision_function(X_scaled)
        probs = 1.0 / (1.0 + np.exp(-np.clip(scores, -10, 10)))
    else:
        probs = model.predict(X_scaled).astype(float)

    preds = (probs >= 0.5).astype(int)
    outputs = []
    for idx, rec in enumerate(records):
        prob = round(float(probs[idx]), 4)
        pred_label = "THREAT" if int(preds[idx]) == 1 else "NORMAL"
        category = _classify_threat_indicator(rec, prob) if pred_label == "THREAT" else "NORMAL"
        outputs.append(
            {
                "index": idx,
                "prediction": pred_label,
                "threat_category": category,
                "confidence": prob if pred_label == "THREAT" else round(1.0 - prob, 4),
                "risk_probability": prob,
                "features": raw_df.iloc[idx].to_dict(),
            }
        )
    return outputs


def _classify_threat_indicator(rec: Dict[str, Any], prob: float) -> str:
    """Derive defensive threat indicator category from flow characteristics."""
    failed_logins = float(rec.get("failed_logins", 0) or 0)
    syn_count = float(rec.get("syn_flag_count", 0) or 0)
    pkt_count = float(rec.get("packet_count", 0) or 0)
    dst_port = int(rec.get("dst_port", 0) or 0)
    duration = float(rec.get("duration", 0) or 0)

    if failed_logins >= 5 or dst_port in (22, 3389, 21) and failed_logins >= 2:
        return "BRUTE_FORCE_INDICATOR"
    if pkt_count >= 400 or syn_count >= 150:
        return "DOS_INDICATOR"
    if duration >= 90 and dst_port in (6667, 8443, 4444):
        return "BOTNET_INDICATOR"
    if syn_count >= 15 and pkt_count <= 15:
        return "SUSPICIOUS_CONNECTION_PATTERN"
    return "UNUSUAL_TRAFFIC_BEHAVIOR" if prob >= 0.5 else "NORMAL"
