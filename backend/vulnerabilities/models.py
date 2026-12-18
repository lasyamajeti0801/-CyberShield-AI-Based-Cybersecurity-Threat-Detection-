"""Vulnerability model with CVSS score, affected asset, and remediation tracking."""
import uuid
from django.db import models
from assets.models import Asset


class RemediationStatus(models.TextChoices):
    OPEN = "OPEN", "Open"
    IN_PROGRESS = "IN_PROGRESS", "In Progress"
    REMEDIATED = "REMEDIATED", "Remediated"
    ACCEPTED_RISK = "ACCEPTED_RISK", "Accepted Risk"


class Vulnerability(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    cve_id = models.CharField(max_length=40, db_index=True)
    title = models.CharField(max_length=220)
    category = models.CharField(max_length=64, default="SOFTWARE_FLAW", db_index=True)
    cvss_score = models.FloatField(default=5.0)
    severity = models.CharField(max_length=16, default="MEDIUM", db_index=True)
    affected_asset = models.ForeignKey(
        Asset, on_delete=models.SET_NULL, null=True, blank=True, related_name="vulnerabilities"
    )
    asset_name = models.CharField(max_length=150, blank=True, default="")
    description = models.TextField(blank=True, default="")
    remediation_recommendation = models.TextField(blank=True, default="")
    remediation_status = models.CharField(
        max_length=24, choices=RemediationStatus.choices, default=RemediationStatus.OPEN, db_index=True
    )
    discovered_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["-cvss_score", "-discovered_at"]

    def save(self, *args, **kwargs):
        if self.cvss_score >= 9.0:
            self.severity = "CRITICAL"
        elif self.cvss_score >= 7.0:
            self.severity = "HIGH"
        elif self.cvss_score >= 4.0:
            self.severity = "MEDIUM"
        else:
            self.severity = "LOW"
        if self.affected_asset and not self.asset_name:
            self.asset_name = self.affected_asset.device_name
        super().save(*args, **kwargs)
