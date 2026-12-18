from rest_framework import serializers
from .models import SecurityReport


class SecurityReportSerializer(serializers.ModelSerializer):
    generated_by_username = serializers.CharField(
        source="generated_by.username", read_only=True, default="system"
    )

    class Meta:
        model = SecurityReport
        fields = [
            "id",
            "title",
            "report_type",
            "period_start",
            "period_end",
            "summary_metrics",
            "generated_by",
            "generated_by_username",
            "created_at",
        ]
        read_only_fields = ["id", "summary_metrics", "generated_by", "created_at"]
