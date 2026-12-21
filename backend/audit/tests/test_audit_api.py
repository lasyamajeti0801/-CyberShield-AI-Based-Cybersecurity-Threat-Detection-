"""Tests for audit log category filtering and search endpoints."""
import pytest
from rest_framework.test import APIClient
from audit.models import AuditCategory
from audit.services import record_audit
from authentication.models import User, UserRole


@pytest.mark.django_db
def test_audit_log_filtering_and_search():
    analyst = User.objects.create_user(
        username="aud_op",
        email="aud@cybershield.local",
        password="StrongPassword!2026",
        role=UserRole.SECURITY_ANALYST,
    )
    record_audit(action="login_verified", category=AuditCategory.AUTH, actor=analyst)
    record_audit(action="report_exported", category=AuditCategory.REPORT, actor=analyst)

    client = APIClient()
    client.force_authenticate(user=analyst)

    res = client.get("/api/v1/audit/logs/?category=REPORT")
    assert res.status_code == 200
    assert res.json()["count"] == 1
    assert res.json()["results"][0]["action"] == "report_exported"
