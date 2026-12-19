"""Tests for scheduled security report Celery task."""
import pytest
from reports.models import SecurityReport
from reports.tasks import generate_scheduled_report_task


@pytest.mark.django_db
def test_generate_scheduled_report_task():
    rep_id = generate_scheduled_report_task.apply(args=("WEEKLY", "Auto Weekly Audit")).get()
    report = SecurityReport.objects.get(id=rep_id)
    assert report.report_type == "WEEKLY"
    assert report.title == "Auto Weekly Audit"
    assert "network_risk_score" in report.summary_metrics
