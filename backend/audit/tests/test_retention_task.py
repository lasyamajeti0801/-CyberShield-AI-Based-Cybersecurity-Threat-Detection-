"""Tests for data retention purge service and Celery task."""
from datetime import timedelta
import pytest
from django.utils import timezone
from audit.models import AuditLog
from audit.tasks import purge_expired_telemetry_task
from monitoring.models import NetworkTrafficLog


@pytest.mark.django_db
def test_purge_expired_telemetry_task():
    old_time = timezone.now() - timedelta(days=120)
    NetworkTrafficLog.objects.create(
        source_ip="10.0.0.1",
        destination_ip="10.0.0.2",
        timestamp=old_time,
    )
    NetworkTrafficLog.objects.create(
        source_ip="10.0.0.3",
        destination_ip="10.0.0.4",
        timestamp=timezone.now(),
    )
    res = purge_expired_telemetry_task.apply(args=(90,)).get()
    assert res["traffic_logs_deleted"] == 1
    assert NetworkTrafficLog.objects.count() == 1
    assert AuditLog.objects.filter(action="data_retention_purge").exists()
