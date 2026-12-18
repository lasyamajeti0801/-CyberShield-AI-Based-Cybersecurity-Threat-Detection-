"""Asset inventory model for CyberShield."""
import uuid
from django.db import models


class AssetType(models.TextChoices):
    SERVER = "SERVER", "Server"
    WORKSTATION = "WORKSTATION", "Workstation"
    NETWORK_DEVICE = "NETWORK_DEVICE", "Network Device"
    CLOUD_INSTANCE = "CLOUD_INSTANCE", "Cloud Instance"
    DATABASE = "DATABASE", "Database"
    IOT = "IOT", "IoT / OT Device"


class AssetStatus(models.TextChoices):
    ACTIVE = "ACTIVE", "Active"
    MAINTENANCE = "MAINTENANCE", "Maintenance"
    QUARANTINED = "QUARANTINED", "Quarantined"
    DECOMMISSIONED = "DECOMMISSIONED", "Decommissioned"


class RiskLevel(models.TextChoices):
    CRITICAL = "CRITICAL", "Critical"
    HIGH = "HIGH", "High"
    MEDIUM = "MEDIUM", "Medium"
    LOW = "LOW", "Low"


class Asset(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    device_name = models.CharField(max_length=150, unique=True)
    ip_address = models.GenericIPAddressField(null=True, blank=True, db_index=True)
    asset_type = models.CharField(max_length=32, choices=AssetType.choices, default=AssetType.SERVER)
    operating_system = models.CharField(max_length=120, default="Linux")
    owner = models.CharField(max_length=120, default="Platform Engineering")
    department = models.CharField(max_length=100, default="IT Operations")
    criticality = models.CharField(max_length=16, choices=RiskLevel.choices, default=RiskLevel.MEDIUM)
    status = models.CharField(max_length=24, choices=AssetStatus.choices, default=AssetStatus.ACTIVE, db_index=True)
    security_risk_level = models.CharField(max_length=16, choices=RiskLevel.choices, default=RiskLevel.LOW, db_index=True)
    risk_score = models.FloatField(default=15.0)
    last_seen = models.DateTimeField(auto_now=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-risk_score", "device_name"]

    def __str__(self) -> str:
        return f"{self.device_name} ({self.asset_type})"
