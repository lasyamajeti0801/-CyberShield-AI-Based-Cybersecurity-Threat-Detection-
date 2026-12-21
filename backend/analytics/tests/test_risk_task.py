"""Tests for periodic risk score snapshot Celery task."""
import pytest
from analytics.models import SecurityRiskSnapshot
from analytics.tasks import snapshot_risk_score_task


@pytest.mark.django_db
def test_snapshot_risk_score_task():
    res = snapshot_risk_score_task.apply().get()
    assert "overall_score" in res
    assert SecurityRiskSnapshot.objects.count() == 1
