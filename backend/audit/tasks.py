"""Data retention enforcement service and Celery task."""
from datetime import timedelta
from typing import Dict
from celery import shared_task
from django.utils import timezone
from anomalies.models import AnomalyEvent
from monitoring.models import NetworkTrafficLog
from .models import AuditCategory, SystemConfiguration
from .services import record_audit


def purge_expired_telemetry(retention_days: int | None = None) -> Dict[str, int]:
    """Delete telemetry records older than the configured retention period."""
    cfg = SystemConfiguration.get_solo()
    days = int(retention_days if retention_days is not None else cfg.data_retention_days)
    cutoff = timezone.now() - timedelta(days=max(days, 1))

    traffic_deleted, _ = NetworkTrafficLog.objects.filter(timestamp__lt=cutoff).delete()
    anomalies_deleted, _ = AnomalyEvent.objects.filter(created_at__lt=cutoff).delete()

    summary = {
        "retention_days": days,
        "traffic_logs_deleted": int(traffic_deleted),
        "anomaly_events_deleted": int(anomalies_deleted),
    }
    record_audit(
        action="data_retention_purge",
        category=AuditCategory.CONFIG,
        target_type="RetentionPolicy",
        details=summary,
    )
    return summary


@shared_task(name="audit.purge_expired_telemetry")
def purge_expired_telemetry_task(retention_days: int | None = None) -> Dict[str, int]:
    return purge_expired_telemetry(retention_days=retention_days)
