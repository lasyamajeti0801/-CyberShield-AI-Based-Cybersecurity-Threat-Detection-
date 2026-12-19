"""Models for ML model registry, threat detections, phishing, and malware metadata analysis."""
import uuid
from django.conf import settings
from django.db import models


class MLModelVersion(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    name = models.CharField(max_length=100)
    version = models.CharField(max_length=32, default="v1")
    algorithm = models.CharField(max_length=64, db_index=True)
    task_type = models.CharField(max_length=24, default="INTRUSION", db_index=True)
    dataset_name = models.CharField(max_length=64, default="SYNTHETIC_BENCHMARK")
    artifact_path = models.CharField(max_length=500)
    accuracy = models.FloatField(default=0.0)
    precision = models.FloatField(default=0.0)
    recall = models.FloatField(default=0.0)
    f1_score = models.FloatField(default=0.0)
    roc_auc = models.FloatField(null=True, blank=True)
    false_positive_rate = models.FloatField(default=0.0)
    inference_latency_ms = models.FloatField(default=0.0)
    confusion_matrix = models.JSONField(default=dict)
    is_active = models.BooleanField(default=False, db_index=True)
    trained_by = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True, blank=True
    )
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-created_at"]

    def __str__(self) -> str:
        return f"{self.name} ({self.algorithm} {self.version})"


class ThreatDetectionEvent(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    source_ip = models.GenericIPAddressField(default="10.0.0.1", db_index=True)
    destination_ip = models.GenericIPAddressField(default="172.16.0.10")
    protocol = models.CharField(max_length=24, default="TCP")
    prediction = models.CharField(max_length=24, db_index=True)
    threat_category = models.CharField(max_length=64, default="NORMAL", db_index=True)
    confidence = models.FloatField(default=0.0)
    risk_probability = models.FloatField(default=0.0)
    model_used = models.ForeignKey(
        MLModelVersion, on_delete=models.SET_NULL, null=True, blank=True, related_name="detections"
    )
    features = models.JSONField(default=dict)
    explanation = models.JSONField(default=dict, blank=True)
    detected_by = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True, blank=True
    )
    created_at = models.DateTimeField(auto_now_add=True, db_index=True)

    class Meta:
        ordering = ["-created_at"]


class PhishingAnalysisRecord(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    input_type = models.CharField(max_length=16, default="URL")
    subject_or_url = models.TextField()
    risk_score = models.FloatField(default=0.0)
    risk_category = models.CharField(max_length=24, default="LOW", db_index=True)
    confidence = models.FloatField(default=0.0)
    suspicious_indicators = models.JSONField(default=list)
    recommended_actions = models.JSONField(default=list)
    analyzed_by = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True, blank=True
    )
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-created_at"]


class MalwareMetadataRecord(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    file_name = models.CharField(max_length=255)
    file_extension = models.CharField(max_length=24, blank=True, default="")
    file_size_bytes = models.BigIntegerField(default=0)
    sha256_hash = models.CharField(max_length=64, blank=True, default="")
    entropy = models.FloatField(default=0.0)
    imported_dlls_count = models.PositiveIntegerField(default=0)
    suspicious_api_count = models.PositiveIntegerField(default=0)
    section_count = models.PositiveIntegerField(default=1)
    has_signature = models.BooleanField(default=True)
    risk_score = models.FloatField(default=0.0)
    risk_category = models.CharField(max_length=24, default="LOW", db_index=True)
    confidence = models.FloatField(default=0.0)
    contributing_indicators = models.JSONField(default=list)
    analyzed_by = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True, blank=True
    )
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-created_at"]
