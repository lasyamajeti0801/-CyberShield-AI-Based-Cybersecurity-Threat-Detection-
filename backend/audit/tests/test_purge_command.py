"""Tests for the purge_expired_data management command."""
from datetime import timedelta
import pytest
from django.core.management import call_command
from django.utils import timezone
from anomalies.models import AnomalyEvent


@pytest.mark.django_db
def test_purge_expired_data_command():
    AnomalyEvent.objects.create(source_ip="10.0.0.1", anomaly_score=0.8, is_anomaly=True)
    old = AnomalyEvent.objects.create(source_ip="10.0.0.2", anomaly_score=0.9, is_anomaly=True)
    AnomalyEvent.objects.filter(id=old.id).update(created_at=timezone.now() - timedelta(days=100))
    call_command("purge_expired_data", days=30)
    assert AnomalyEvent.objects.count() == 1
