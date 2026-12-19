"""Models for network traffic telemetry and dataset uploads."""
import uuid
from django.conf import settings
from django.db import models
from django.utils import timezone


class TrafficStatus(models.TextChoices):
    NORMAL = "NORMAL", "Normal"
    SUSPICIOUS = "SUSPICIOUS", "Suspicious"
    MALICIOUS = "MALICIOUS", "Malicious"


class NetworkTrafficLog(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    timestamp = models.DateTimeField(default=timezone.now, db_index=True)
    source_ip = models.GenericIPAddressField(db_index=True)
    destination_ip = models.GenericIPAddressField(db_index=True)
    source_port = models.PositiveIntegerField(default=0)
    destination_port = models.PositiveIntegerField(default=80, db_index=True)
    protocol = models.CharField(max_length=24, default="TCP", db_index=True)
    duration = models.FloatField(default=0.0)
    src_bytes = models.BigIntegerField(default=0)
    dst_bytes = models.BigIntegerField(default=0)
    packet_count = models.IntegerField(default=1)
    failed_logins = models.IntegerField(default=0)
    syn_flag_count = models.IntegerField(default=0)
    ack_flag_count = models.IntegerField(default=0)
    status = models.CharField(
        max_length=24, choices=TrafficStatus.choices, default=TrafficStatus.NORMAL, db_index=True
    )
    threat_category = models.CharField(max_length=64, default="NORMAL", db_index=True)
    confidence_score = models.FloatField(default=0.0)
    dataset_source = models.CharField(max_length=64, blank=True, default="LIVE_INGEST")
    ingested_by = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True, blank=True
    )
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-timestamp"]

    def __str__(self) -> str:
        return f"{self.source_ip} -> {self.destination_ip} ({self.protocol}) [{self.status}]"


class DatasetRecord(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    name = models.CharField(max_length=150)
    dataset_type = models.CharField(max_length=32, default="CUSTOM", db_index=True)
    file_name = models.CharField(max_length=255)
    file_path = models.CharField(max_length=500, blank=True, default="")
    row_count = models.PositiveIntegerField(default=0)
    column_count = models.PositiveIntegerField(default=0)
    is_valid = models.BooleanField(default=True)
    validation_report = models.JSONField(default=dict)
    uploaded_by = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True, blank=True
    )
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-created_at"]
