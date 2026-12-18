"""Serializers for audit logs and system settings."""
from rest_framework import serializers
from .models import AuditLog, SystemConfiguration


class AuditLogSerializer(serializers.ModelSerializer):
    class Meta:
        model = AuditLog
        fields = [
            "id",
            "actor",
            "actor_username",
            "category",
            "action",
            "target_type",
            "target_id",
            "ip_address",
            "status",
            "details",
            "created_at",
        ]


class SystemConfigurationSerializer(serializers.ModelSerializer):
    class Meta:
        model = SystemConfiguration
        fields = [
            "id",
            "organization_name",
            "anomaly_threshold",
            "intrusion_confidence_threshold",
            "risk_weight_threat",
            "risk_weight_anomaly",
            "risk_weight_asset",
            "risk_weight_vuln",
            "data_retention_days",
            "email_notifications",
            "realtime_alerts_enabled",
            "enforce_mfa_admins",
            "auto_lockout_threshold",
            "security_policy_notes",
            "updated_at",
        ]
        read_only_fields = ["id", "updated_at"]
