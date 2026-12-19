"""AuditLog and SystemConfiguration models."""
import uuid
from django.conf import settings
from django.db import models


class AuditCategory(models.TextChoices):
    AUTH = "AUTH", "Authentication"
    CONFIG = "CONFIG", "Configuration"
    INCIDENT = "INCIDENT", "Incident"
    ALERT = "ALERT", "Alert"
    MODEL = "MODEL", "Model & Dataset"
    REPORT = "REPORT", "Report"
    ADMIN = "ADMIN", "Administration"


class AuditLog(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    actor = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="audit_logs",
    )
    actor_username = models.CharField(max_length=150, default="system", db_index=True)
    category = models.CharField(
        max_length=24, choices=AuditCategory.choices, default=AuditCategory.ADMIN, db_index=True
    )
    action = models.CharField(max_length=128, db_index=True)
    target_type = models.CharField(max_length=64, blank=True, default="")
    target_id = models.CharField(max_length=128, blank=True, default="")
    ip_address = models.GenericIPAddressField(null=True, blank=True)
    status = models.CharField(max_length=16, default="SUCCESS")
    details = models.JSONField(default=dict, blank=True)
    created_at = models.DateTimeField(auto_now_add=True, db_index=True)

    class Meta:
        ordering = ["-created_at"]

    def __str__(self) -> str:
        return f"[{self.category}] {self.actor_username}: {self.action}"


class SystemConfiguration(models.Model):
    """Centralized CyberShield platform settings and security policies."""

    id = models.PositiveSmallIntegerField(primary_key=True, default=1, editable=False)
    organization_name = models.CharField(max_length=150, default="CyberShield Enterprise SOC")
    anomaly_threshold = models.FloatField(default=0.72)
    intrusion_confidence_threshold = models.FloatField(default=0.65)
    risk_weight_threat = models.FloatField(default=0.35)
    risk_weight_anomaly = models.FloatField(default=0.25)
    risk_weight_asset = models.FloatField(default=0.20)
    risk_weight_vuln = models.FloatField(default=0.20)
    data_retention_days = models.PositiveIntegerField(default=90)
    email_notifications = models.BooleanField(default=True)
    realtime_alerts_enabled = models.BooleanField(default=True)
    enforce_mfa_admins = models.BooleanField(default=False)
    auto_lockout_threshold = models.PositiveSmallIntegerField(default=5)
    security_policy_notes = models.TextField(
        default="Defensive monitoring authorized for enterprise internal subnets and approved log sources only."
    )
    updated_by = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True, blank=True
    )
    updated_at = models.DateTimeField(auto_now=True)

    @classmethod
    def get_solo(cls) -> "SystemConfiguration":
        obj, _ = cls.objects.get_or_create(pk=1)
        return obj
