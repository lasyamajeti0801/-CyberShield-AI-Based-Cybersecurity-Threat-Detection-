"""ThreatIndicator model for trusted intelligence feeds and IOC history."""
import uuid
from django.db import models
from django.utils import timezone


class IndicatorType(models.TextChoices):
    IP = "IP", "IP Address"
    DOMAIN = "DOMAIN", "Domain"
    URL = "URL", "URL"
    HASH = "HASH", "File Hash"
    EMAIL = "EMAIL", "Email Address"


class ThreatIndicator(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    indicator_type = models.CharField(max_length=16, choices=IndicatorType.choices, db_index=True)
    value = models.CharField(max_length=320, db_index=True)
    category = models.CharField(max_length=64, default="MALICIOUS_INFRASTRUCTURE", db_index=True)
    severity = models.CharField(max_length=16, default="HIGH", db_index=True)
    confidence = models.FloatField(default=0.85)
    source_feed = models.CharField(max_length=120, default="Trusted-MISP-Feed")
    description = models.TextField(blank=True, default="")
    is_active = models.BooleanField(default=True, db_index=True)
    first_seen = models.DateTimeField(default=timezone.now)
    last_seen = models.DateTimeField(default=timezone.now)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-last_seen", "-created_at"]

    def __str__(self) -> str:
        return f"[{self.indicator_type}] {self.value}"
