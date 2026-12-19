"""AnomalyEvent model for unsupervised anomaly scoring and historical tracking."""
import uuid
from django.conf import settings
from django.db import models


class AnomalyEvent(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    source_ip = models.GenericIPAddressField(default="10.0.0.1", db_index=True)
    detector_type = models.CharField(max_length=32, default="isolation_forest", db_index=True)
    anomaly_score = models.FloatField(default=0.0)
    threshold_used = models.FloatField(default=0.72)
    is_anomaly = models.BooleanField(default=False, db_index=True)
    severity = models.CharField(max_length=16, default="LOW", db_index=True)
    features = models.JSONField(default=dict)
    summary = models.CharField(max_length=255, blank=True, default="")
    detected_by = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True, blank=True
    )
    created_at = models.DateTimeField(auto_now_add=True, db_index=True)

    class Meta:
        ordering = ["-created_at"]
