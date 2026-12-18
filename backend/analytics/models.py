"""Models for User Behavior Analytics (UBA) and Security Risk Scoring."""
import uuid
from django.db import models
from django.utils import timezone


class UserBehaviorRecord(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    username = models.CharField(max_length=150, db_index=True)
    source_ip = models.GenericIPAddressField()
    device_fingerprint = models.CharField(max_length=160, default="Workstation-Browser")
    location = models.CharField(max_length=100, default="Enterprise-HQ")
    login_hour = models.PositiveSmallIntegerField(default=10)
    failed_attempts = models.PositiveIntegerField(default=0)
    uba_risk_score = models.FloatField(default=0.0)
    is_anomalous = models.BooleanField(default=False, db_index=True)
    anomaly_flags = models.JSONField(default=list)
    event_time = models.DateTimeField(default=timezone.now, db_index=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-event_time", "-created_at"]


class SecurityRiskSnapshot(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    overall_score = models.FloatField(default=0.0)
    risk_level = models.CharField(max_length=16, default="LOW")
    threat_component = models.FloatField(default=0.0)
    anomaly_component = models.FloatField(default=0.0)
    asset_component = models.FloatField(default=0.0)
    vulnerability_component = models.FloatField(default=0.0)
    incident_component = models.FloatField(default=0.0)
    weights_used = models.JSONField(default=dict)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-created_at"]
