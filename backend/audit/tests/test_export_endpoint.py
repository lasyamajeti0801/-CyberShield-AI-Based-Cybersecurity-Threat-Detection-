"""Tests for /api/v1/audit/logs/export/ CSV export endpoint."""
import pytest
from rest_framework.test import APIClient
from audit.models import AuditCategory
from audit.services import record_audit
from authentication.models import User, UserRole


@pytest.mark.django_db
def test_audit_logs_csv_export_endpoint():
    analyst = User.objects.create_user(
        username="aud_exp",
        email="audexp@cybershield.local",
        password="StrongPassword!2026",
        role=UserRole.SECURITY_ANALYST,
    )
    record_audit(action="=FORMULA_TEST", category=AuditCategory.ADMIN, actor=analyst)

    client = APIClient()
    client.force_authenticate(user=analyst)
    res = client.get("/api/v1/audit/logs/export/")
    assert res.status_code == 200
    assert "text/csv" in res["Content-Type"]
    assert b"'=FORMULA_TEST" in res.content
