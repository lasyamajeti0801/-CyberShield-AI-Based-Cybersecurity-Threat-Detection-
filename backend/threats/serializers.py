"""Serializers for ML models, threat detections, phishing, and malware metadata."""
from rest_framework import serializers
from .models import (
    MalwareMetadataRecord,
    MLModelVersion,
    PhishingAnalysisRecord,
    ThreatDetectionEvent,
)


class MLModelVersionSerializer(serializers.ModelSerializer):
    class Meta:
        model = MLModelVersion
        fields = [
            "id",
            "name",
            "version",
            "algorithm",
            "task_type",
            "dataset_name",
            "accuracy",
            "precision",
            "recall",
            "f1_score",
            "roc_auc",
            "false_positive_rate",
            "inference_latency_ms",
            "confusion_matrix",
            "is_active",
            "created_at",
        ]


class ThreatDetectionEventSerializer(serializers.ModelSerializer):
    model_name = serializers.CharField(source="model_used.name", read_only=True, default="")

    class Meta:
        model = ThreatDetectionEvent
        fields = [
            "id",
            "source_ip",
            "destination_ip",
            "protocol",
            "prediction",
            "threat_category",
            "confidence",
            "risk_probability",
            "model_used",
            "model_name",
            "features",
            "explanation",
            "created_at",
        ]


class PhishingAnalysisSerializer(serializers.ModelSerializer):
    class Meta:
        model = PhishingAnalysisRecord
        fields = "__all__"


class MalwareMetadataSerializer(serializers.ModelSerializer):
    class Meta:
        model = MalwareMetadataRecord
        fields = "__all__"
