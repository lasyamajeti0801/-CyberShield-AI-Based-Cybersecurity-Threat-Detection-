"""Serializers for network traffic logs and dataset uploads."""
from rest_framework import serializers
from .models import DatasetRecord, NetworkTrafficLog


class NetworkTrafficLogSerializer(serializers.ModelSerializer):
    total_bytes = serializers.SerializerMethodField()

    class Meta:
        model = NetworkTrafficLog
        fields = [
            "id",
            "timestamp",
            "source_ip",
            "destination_ip",
            "source_port",
            "destination_port",
            "protocol",
            "duration",
            "src_bytes",
            "dst_bytes",
            "total_bytes",
            "packet_count",
            "failed_logins",
            "syn_flag_count",
            "ack_flag_count",
            "status",
            "threat_category",
            "confidence_score",
            "dataset_source",
            "created_at",
        ]
        read_only_fields = ["id", "created_at"]

    def get_total_bytes(self, obj) -> int:
        return int((obj.src_bytes or 0) + (obj.dst_bytes or 0))


class DatasetRecordSerializer(serializers.ModelSerializer):
    class Meta:
        model = DatasetRecord
        fields = [
            "id",
            "name",
            "dataset_type",
            "file_name",
            "row_count",
            "column_count",
            "is_valid",
            "validation_report",
            "created_at",
        ]
