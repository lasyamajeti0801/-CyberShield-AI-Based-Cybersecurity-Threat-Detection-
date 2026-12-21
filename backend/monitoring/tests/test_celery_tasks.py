"""Tests for monitoring Celery batch ingestion task."""
import pytest
from monitoring.models import NetworkTrafficLog
from monitoring.tasks import ingest_traffic_batch_task


@pytest.mark.django_db
def test_celery_ingest_traffic_batch_task():
    result = ingest_traffic_batch_task.apply(
        args=(
            [
                {
                    "source_ip": "10.0.9.10",
                    "destination_ip": "172.16.0.20",
                    "protocol": "HTTPS",
                    "src_bytes": 1200,
                    "dst_bytes": 3400,
                    "packet_count": 15,
                    "label": "NORMAL",
                },
                {
                    "source_ip": "10.0.9.99",
                    "destination_ip": "172.16.0.20",
                    "protocol": "TCP",
                    "src_bytes": 55000,
                    "dst_bytes": 100,
                    "packet_count": 900,
                    "syn_flag_count": 320,
                    "label": "DOS",
                },
            ],
            "CELERY_TEST",
        )
    ).get()
    assert result == 2
    assert NetworkTrafficLog.objects.filter(dataset_source="CELERY_TEST").count() == 2
