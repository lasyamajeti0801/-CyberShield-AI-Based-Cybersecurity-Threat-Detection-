from rest_framework import serializers
from .models import SecurityAlert


class SecurityAlertSerializer(serializers.ModelSerializer):
    acknowledged_by_username = serializers.CharField(
        source="acknowledged_by.username", read_only=True, default=""
    )
    resolved_by_username = serializers.CharField(
        source="resolved_by.username", read_only=True, default=""
    )

    class Meta:
        model = SecurityAlert
        fields = [
            "id",
            "title",
            "description",
            "category",
            "severity",
            "status",
            "source_ip",
            "target_asset",
            "confidence_score",
            "metadata",
            "acknowledged_by",
            "acknowledged_by_username",
            "acknowledged_at",
            "resolved_by",
            "resolved_by_username",
            "resolved_at",
            "resolution_note",
            "created_at",
        ]
        read_only_fields = [
            "id",
            "acknowledged_by",
            "acknowledged_at",
            "resolved_by",
            "resolved_at",
            "created_at",
        ]
