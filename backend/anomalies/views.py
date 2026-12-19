"""Views for anomaly scoring, configurable thresholds, and historical comparison."""
from pathlib import Path
import numpy as np
from django.conf import settings
from django.db.models import Avg, Count
from rest_framework import status, viewsets
from rest_framework.response import Response
from rest_framework.views import APIView

from audit.models import SystemConfiguration
from authentication.permissions import ReadOnlyOrAnalyst
from machine_learning.inference.registry import load_model_artifact, save_model_artifact
from machine_learning.preprocessing.datasets import generate_synthetic_network_dataset
from machine_learning.preprocessing.pipeline import (
    prepare_train_test_data,
    transform_records_for_inference,
)
from machine_learning.training.anomaly import train_and_evaluate_anomaly_models
from threats.models import MLModelVersion
from .models import AnomalyEvent
from .serializers import AnomalyEventSerializer


def _ensure_anomaly_model(detector_type: str, user=None) -> MLModelVersion:
    existing = MLModelVersion.objects.filter(
        task_type="ANOMALY", algorithm=detector_type
    ).first()
    if existing and Path(existing.artifact_path).exists():
        return existing

    df = generate_synthetic_network_dataset(n_samples=320, seed=42)
    split = prepare_train_test_data(df, test_size=0.25, random_state=42)
    trained = train_and_evaluate_anomaly_models(split)
    created = None
    for algo_name, bundle in trained.items():
        m = bundle["metrics"]
        manifest = save_model_artifact(
            name=f"cybershield_{algo_name}",
            version="v1",
            algorithm=algo_name,
            model=bundle["model"],
            scaler=split.scaler,
            metrics=m,
            dataset_name="SYNTHETIC_BASELINE",
            models_dir=settings.CYBERSHIELD_MODELS_DIR,
        )
        obj = MLModelVersion.objects.create(
            name=manifest["name"],
            version="v1",
            algorithm=algo_name,
            task_type="ANOMALY",
            dataset_name="SYNTHETIC_BASELINE",
            artifact_path=manifest["artifact_path"],
            accuracy=m["accuracy"],
            precision=m["precision"],
            recall=m["recall"],
            f1_score=m["f1_score"],
            roc_auc=m["roc_auc"],
            false_positive_rate=m["false_positive_rate"],
            inference_latency_ms=m["inference_latency_ms"],
            confusion_matrix=m["confusion_matrix"],
            is_active=True,
            trained_by=user if getattr(user, "is_authenticated", False) else None,
        )
        if algo_name == detector_type:
            created = obj
    return created or obj


def _score_to_severity(score: float, is_anomaly: bool) -> str:
    if not is_anomaly:
        return "INFO" if score < 0.4 else "LOW"
    if score >= 0.90:
        return "CRITICAL"
    if score >= 0.78:
        return "HIGH"
    return "MEDIUM"


class AnomalyEventViewSet(viewsets.ReadOnlyModelViewSet):
    queryset = AnomalyEvent.objects.all()
    serializer_class = AnomalyEventSerializer
    permission_classes = [ReadOnlyOrAnalyst]
    filterset_fields = ["detector_type", "is_anomaly", "severity"]
    search_fields = ["source_ip", "summary", "detector_type"]


class AnomalyDetectView(APIView):
    """Run anomaly detection (Isolation Forest, Autoencoder, Statistical) with configurable threshold."""

    permission_classes = [ReadOnlyOrAnalyst]

    def post(self, request):
        detector_type = request.data.get("detector_type", "isolation_forest")
        if detector_type not in ("isolation_forest", "autoencoder", "statistical_zscore"):
            return Response(
                {"detail": "detector_type must be isolation_forest, autoencoder, or statistical_zscore."},
                status=status.HTTP_400_BAD_REQUEST,
            )

        records = request.data.get("records")
        if not isinstance(records, list):
            records = [request.data] if isinstance(request.data, dict) else []
        if not records:
            return Response({"detail": "Provide flow records for anomaly scoring."}, status=status.HTTP_400_BAD_REQUEST)

        cfg = SystemConfiguration.get_solo()
        threshold = float(request.data.get("threshold", cfg.anomaly_threshold))
        model_obj = _ensure_anomaly_model(detector_type, user=request.user)
        bundle = load_model_artifact(model_obj.artifact_path)
        model = bundle["model"]
        scaler = bundle["scaler"]

        X_scaled, raw_df = transform_records_for_inference(records, scaler=scaler)
        if hasattr(model, "anomaly_score"):
            scores = np.clip(model.anomaly_score(X_scaled), 0.0, 1.0)
        else:
            raw_s = -model.decision_function(X_scaled)
            scores = np.clip(1.0 / (1.0 + np.exp(-raw_s * 3.0)), 0.0, 1.0)

        events = []
        for idx, rec in enumerate(records):
            sc = round(float(scores[idx]), 4)
            is_anom = sc >= threshold
            sev = _score_to_severity(sc, is_anom)
            ev = AnomalyEvent.objects.create(
                source_ip=str(rec.get("source_ip", "10.0.0.10")),
                detector_type=detector_type,
                anomaly_score=sc,
                threshold_used=threshold,
                is_anomaly=is_anom,
                severity=sev,
                features=raw_df.iloc[idx].to_dict(),
                summary=f"{detector_type} score {sc:.2f} vs threshold {threshold:.2f}",
                detected_by=request.user,
            )
            events.append(ev)

        return Response(
            {
                "detector_type": detector_type,
                "threshold": threshold,
                "events": AnomalyEventSerializer(events, many=True).data,
            },
            status=status.HTTP_201_CREATED,
        )


class AnomalyComparisonView(APIView):
    """Historical anomaly comparison across detectors and severity levels."""

    permission_classes = [ReadOnlyOrAnalyst]

    def get(self, request):
        qs = AnomalyEvent.objects.all()
        by_detector = list(
            qs.values("detector_type")
            .annotate(
                total=Count("id"),
                avg_score=Avg("anomaly_score"),
            )
            .order_by("detector_type")
        )
        by_severity = list(qs.values("severity").annotate(count=Count("id")).order_by("-count"))
        return Response(
            {
                "total_analyzed": qs.count(),
                "total_anomalies": qs.filter(is_anomaly=True).count(),
                "by_detector": by_detector,
                "by_severity": by_severity,
            }
        )
