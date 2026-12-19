"""Views for ML training, intrusion detection, XAI (SHAP/LIME), phishing, and malware metadata."""
from pathlib import Path
import pandas as pd
from django.conf import settings
from rest_framework import status, viewsets
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.views import APIView

from audit.models import AuditCategory
from audit.services import record_audit
from authentication.permissions import ReadOnlyOrAnalyst
from machine_learning.evaluation.metrics import select_best_model_entry
from machine_learning.explainability.explainer import explain_prediction
from machine_learning.inference.registry import predict_records, save_model_artifact
from machine_learning.preprocessing.datasets import generate_synthetic_network_dataset
from machine_learning.preprocessing.pipeline import prepare_train_test_data
from machine_learning.training.anomaly import train_and_evaluate_anomaly_models
from machine_learning.training.supervised import train_and_evaluate_supervised
from monitoring.models import DatasetRecord
from .analyzers import analyze_phishing_offline, classify_malware_metadata
from .models import (
    MalwareMetadataRecord,
    MLModelVersion,
    PhishingAnalysisRecord,
    ThreatDetectionEvent,
)
from .serializers import (
    MalwareMetadataSerializer,
    MLModelVersionSerializer,
    PhishingAnalysisSerializer,
    ThreatDetectionEventSerializer,
)


def ensure_active_intrusion_model(user=None) -> MLModelVersion:
    """Return active intrusion model or train a baseline Random Forest on synthetic data."""
    active = MLModelVersion.objects.filter(task_type="INTRUSION", is_active=True).first()
    if active and Path(active.artifact_path).exists():
        return active

    df = generate_synthetic_network_dataset(n_samples=400, seed=42)
    split = prepare_train_test_data(df, test_size=0.25, random_state=42)
    trained = train_and_evaluate_supervised(split, algorithms=["random_forest"])
    bundle = trained["random_forest"]
    manifest = save_model_artifact(
        name="cybershield_random_forest",
        version="v1",
        algorithm="random_forest",
        model=bundle["model"],
        scaler=split.scaler,
        metrics=bundle["metrics"],
        dataset_name="SYNTHETIC_BASELINE",
        models_dir=settings.CYBERSHIELD_MODELS_DIR,
        background_sample=split.X_train[:60],
    )
    m = bundle["metrics"]
    return MLModelVersion.objects.create(
        name=manifest["name"],
        version=manifest["version"],
        algorithm="random_forest",
        task_type="INTRUSION",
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


class MLModelVersionViewSet(viewsets.ReadOnlyModelViewSet):
    queryset = MLModelVersion.objects.all()
    serializer_class = MLModelVersionSerializer
    permission_classes = [ReadOnlyOrAnalyst]
    filterset_fields = ["algorithm", "task_type", "is_active", "dataset_name"]

    @action(detail=True, methods=["post"])
    def activate(self, request, pk=None):
        model_obj = self.get_object()
        MLModelVersion.objects.filter(task_type=model_obj.task_type).update(is_active=False)
        model_obj.is_active = True
        model_obj.save(update_fields=["is_active"])
        record_audit(
            action="model_activated",
            category=AuditCategory.MODEL,
            actor=request.user,
            target_type="MLModelVersion",
            target_id=str(model_obj.id),
            details={"algorithm": model_obj.algorithm, "version": model_obj.version},
        )
        return Response(MLModelVersionSerializer(model_obj).data)


class TrainModelsView(APIView):
    """Train and evaluate selected supervised & anomaly ML algorithms on a validated dataset."""

    permission_classes = [ReadOnlyOrAnalyst]

    def post(self, request):
        dataset_id = request.data.get("dataset_id")
        algorithms = request.data.get("algorithms") or ["random_forest", "xgboost"]
        include_anomaly = bool(request.data.get("include_anomaly", False))

        if dataset_id:
            ds = DatasetRecord.objects.filter(id=dataset_id, is_valid=True).first()
            if not ds or not ds.file_path or not Path(ds.file_path).exists():
                return Response(
                    {"detail": "Valid uploaded dataset file not found."},
                    status=status.HTTP_404_NOT_FOUND,
                )
            df = pd.read_csv(ds.file_path)
            dataset_name = ds.name
        else:
            df = generate_synthetic_network_dataset(n_samples=400, seed=42)
            dataset_name = "SYNTHETIC_BENCHMARK"

        split = prepare_train_test_data(df, test_size=0.25, random_state=42)
        sup_algos = [a for a in algorithms if a in ("random_forest", "logistic_regression", "decision_tree", "svm", "xgboost", "ann")]
        results = train_and_evaluate_supervised(split, algorithms=sup_algos) if sup_algos else {}

        created_models = []
        version_tag = f"v{MLModelVersion.objects.count() + 1}"

        for algo_name, bundle in results.items():
            m = bundle["metrics"]
            manifest = save_model_artifact(
                name=f"cybershield_{algo_name}",
                version=version_tag,
                algorithm=algo_name,
                model=bundle["model"],
                scaler=split.scaler,
                metrics=m,
                dataset_name=dataset_name,
                models_dir=settings.CYBERSHIELD_MODELS_DIR,
                background_sample=split.X_train[:60],
            )
            obj = MLModelVersion.objects.create(
                name=manifest["name"],
                version=version_tag,
                algorithm=algo_name,
                task_type="INTRUSION",
                dataset_name=dataset_name,
                artifact_path=manifest["artifact_path"],
                accuracy=m["accuracy"],
                precision=m["precision"],
                recall=m["recall"],
                f1_score=m["f1_score"],
                roc_auc=m["roc_auc"],
                false_positive_rate=m["false_positive_rate"],
                inference_latency_ms=m["inference_latency_ms"],
                confusion_matrix=m["confusion_matrix"],
                is_active=False,
                trained_by=request.user,
            )
            created_models.append(obj)

        if include_anomaly:
            anom_results = train_and_evaluate_anomaly_models(split)
            for algo_name, bundle in anom_results.items():
                m = bundle["metrics"]
                manifest = save_model_artifact(
                    name=f"cybershield_{algo_name}",
                    version=version_tag,
                    algorithm=algo_name,
                    model=bundle["model"],
                    scaler=split.scaler,
                    metrics=m,
                    dataset_name=dataset_name,
                    models_dir=settings.CYBERSHIELD_MODELS_DIR,
                    background_sample=split.X_train[:60],
                )
                obj = MLModelVersion.objects.create(
                    name=manifest["name"],
                    version=version_tag,
                    algorithm=algo_name,
                    task_type="ANOMALY",
                    dataset_name=dataset_name,
                    artifact_path=manifest["artifact_path"],
                    accuracy=m["accuracy"],
                    precision=m["precision"],
                    recall=m["recall"],
                    f1_score=m["f1_score"],
                    roc_auc=m["roc_auc"],
                    false_positive_rate=m["false_positive_rate"],
                    inference_latency_ms=m["inference_latency_ms"],
                    confusion_matrix=m["confusion_matrix"],
                    is_active=False,
                    trained_by=request.user,
                )
                created_models.append(obj)

        # Auto-select best intrusion model if none active
        intrusion_models = [m for m in created_models if m.task_type == "INTRUSION"]
        if intrusion_models and not MLModelVersion.objects.filter(task_type="INTRUSION", is_active=True).exists():
            best_dict = select_best_model_entry(
                [{"id": str(x.id), "metrics": {"f1_score": x.f1_score, "roc_auc": x.roc_auc, "false_positive_rate": x.false_positive_rate}} for x in intrusion_models]
            )
            if best_dict:
                MLModelVersion.objects.filter(id=best_dict["id"]).update(is_active=True)

        record_audit(
            action="models_trained",
            category=AuditCategory.MODEL,
            actor=request.user,
            target_type="MLModelVersion",
            target_id=str(len(created_models)),
            details={"algorithms": algorithms, "dataset": dataset_name},
        )
        refreshed = MLModelVersion.objects.filter(id__in=[m.id for m in created_models])
        return Response(
            {
                "preprocessing": split.stats,
                "trained_models": MLModelVersionSerializer(refreshed, many=True).data,
            },
            status=status.HTTP_201_CREATED,
        )


class ThreatDetectionEventViewSet(viewsets.ReadOnlyModelViewSet):
    queryset = ThreatDetectionEvent.objects.select_related("model_used").all()
    serializer_class = ThreatDetectionEventSerializer
    permission_classes = [ReadOnlyOrAnalyst]
    filterset_fields = ["prediction", "threat_category", "protocol"]
    search_fields = ["source_ip", "destination_ip", "threat_category"]


class IntrusionDetectView(APIView):
    """Run AI intrusion inference on supplied network flow records."""

    permission_classes = [ReadOnlyOrAnalyst]

    def post(self, request):
        records = request.data.get("records")
        if not isinstance(records, list):
            records = [request.data] if isinstance(request.data, dict) else []
        if not records:
            return Response({"detail": "Provide at least one flow record."}, status=status.HTTP_400_BAD_REQUEST)

        model_id = request.data.get("model_id")
        if model_id:
            model_obj = MLModelVersion.objects.filter(id=model_id).first()
        else:
            model_obj = ensure_active_intrusion_model(user=request.user)

        if not model_obj or not Path(model_obj.artifact_path).exists():
            model_obj = ensure_active_intrusion_model(user=request.user)

        predictions = predict_records(model_obj.artifact_path, records)
        events = []
        for idx, pred in enumerate(predictions):
            rec = records[idx]
            ev = ThreatDetectionEvent.objects.create(
                source_ip=str(rec.get("source_ip", "10.0.0.50")),
                destination_ip=str(rec.get("destination_ip", "172.16.0.10")),
                protocol=str(rec.get("protocol", rec.get("protocol_type", "TCP"))).upper()[:24],
                prediction=pred["prediction"],
                threat_category=pred["threat_category"],
                confidence=pred["confidence"],
                risk_probability=pred["risk_probability"],
                model_used=model_obj,
                features=pred["features"],
                detected_by=request.user,
            )
            events.append(ev)

        return Response(
            {
                "model": MLModelVersionSerializer(model_obj).data,
                "detections": ThreatDetectionEventSerializer(events, many=True).data,
            },
            status=status.HTTP_201_CREATED,
        )


class ExplainPredictionView(APIView):
    """Generate SHAP and LIME explanations for a network flow record."""

    permission_classes = [ReadOnlyOrAnalyst]

    def post(self, request):
        record = request.data.get("record") or request.data
        method = request.data.get("method", "both")
        model_id = request.data.get("model_id")
        model_obj = (
            MLModelVersion.objects.filter(id=model_id).first()
            if model_id
            else ensure_active_intrusion_model(user=request.user)
        )
        if not model_obj or not Path(model_obj.artifact_path).exists():
            model_obj = ensure_active_intrusion_model(user=request.user)

        explanation = explain_prediction(model_obj.artifact_path, record, method=method)
        explanation["model"] = {
            "id": str(model_obj.id),
            "name": model_obj.name,
            "algorithm": model_obj.algorithm,
            "version": model_obj.version,
        }
        return Response(explanation)


class PhishingAnalyzeView(APIView):
    """Safe offline phishing URL and email text analyzer."""

    permission_classes = [ReadOnlyOrAnalyst]

    def post(self, request):
        url = request.data.get("url", "")
        email_text = request.data.get("email_text", "")
        if not url and not email_text:
            return Response(
                {"detail": "Supply either 'url' or 'email_text' for offline analysis."},
                status=status.HTTP_400_BAD_REQUEST,
            )
        result = analyze_phishing_offline(url=url, email_text=email_text)
        record = PhishingAnalysisRecord.objects.create(**result, analyzed_by=request.user)
        return Response(PhishingAnalysisSerializer(record).data, status=status.HTTP_201_CREATED)


class PhishingHistoryViewSet(viewsets.ReadOnlyModelViewSet):
    queryset = PhishingAnalysisRecord.objects.all()
    serializer_class = PhishingAnalysisSerializer
    permission_classes = [ReadOnlyOrAnalyst]


class MalwareClassifyView(APIView):
    """Safe static file metadata risk classifier (never executes files)."""

    permission_classes = [ReadOnlyOrAnalyst]

    def post(self, request):
        file_name = request.data.get("file_name")
        if not file_name:
            return Response({"detail": "file_name is required."}, status=status.HTTP_400_BAD_REQUEST)
        res = classify_malware_metadata(request.data)
        record = MalwareMetadataRecord.objects.create(
            file_name=file_name,
            file_extension=request.data.get("file_extension", Path(file_name).suffix),
            file_size_bytes=int(request.data.get("file_size_bytes", 0) or 0),
            sha256_hash=request.data.get("sha256_hash", ""),
            entropy=float(request.data.get("entropy", 5.0) or 5.0),
            imported_dlls_count=int(request.data.get("imported_dlls_count", 0) or 0),
            suspicious_api_count=int(request.data.get("suspicious_api_count", 0) or 0),
            section_count=int(request.data.get("section_count", 1) or 1),
            has_signature=bool(request.data.get("has_signature", True)),
            risk_score=res["risk_score"],
            risk_category=res["risk_category"],
            confidence=res["confidence"],
            contributing_indicators=res["contributing_indicators"],
            analyzed_by=request.user,
        )
        return Response(MalwareMetadataSerializer(record).data, status=status.HTTP_201_CREATED)


class MalwareHistoryViewSet(viewsets.ReadOnlyModelViewSet):
    queryset = MalwareMetadataRecord.objects.all()
    serializer_class = MalwareMetadataSerializer
    permission_classes = [ReadOnlyOrAnalyst]
