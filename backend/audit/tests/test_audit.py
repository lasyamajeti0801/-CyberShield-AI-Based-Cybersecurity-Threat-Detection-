"""Tests for audit logging, sensitive field redaction, and system configuration."""
import pytest
from rest_framework.test import APIClient
from audit.models import AuditLog
from audit.services import redact_sensitive
from authentication.models import User, UserRole


def test_redact_sensitive_fields():
    payload = {
        "username": "alice",
        "password": "my-secret-password",
        "nested": {"access_token": "abc.def.ghi", "safe_key": "ok"},
    }
    redacted = redact_sensitive(payload)
    assert redacted["password"] == "[REDACTED]"
    assert redacted["nested"]["access_token"] == "[REDACTED]"
    assert redacted["nested"]["safe_key"] == "ok"


@pytest.mark.django_db
def test_settings_rbac_and_audit_trail():
    analyst = User.objects.create_user(
        username="analyst_a",
        email="aa@cybershield.local",
        password="StrongPassword!2026",
        role=UserRole.SECURITY_ANALYST,
    )
    sec_admin = User.objects.create_user(
        username="admin_a",
        email="ada@cybershield.local",
        password="StrongPassword!2026",
        role=UserRole.SECURITY_ADMIN,
    )
    client = APIClient()
    client.force_authenticate(user=analyst)
    assert client.get("/api/v1/audit/settings/").status_code == 200
    assert (
        client.patch(
            "/api/v1/audit/settings/", {"anomaly_threshold": 0.8}, format="json"
        ).status_code
        == 403
    )

    client.force_authenticate(user=sec_admin)
    res = client.patch(
        "/api/v1/audit/settings/", {"anomaly_threshold": 0.8}, format="json"
    )
    assert res.status_code == 200
    assert res.json()["anomaly_threshold"] == 0.8
    assert AuditLog.objects.filter(action="system_configuration_updated").exists()
