"""Tests for /api/v1/auth/roles/ RBAC role matrix endpoint."""
import pytest
from rest_framework.test import APIClient
from authentication.models import User, UserRole


@pytest.mark.django_db
def test_auth_roles_matrix_endpoint():
    user = User.objects.create_user(
        username="role_viewer",
        email="rv@cybershield.local",
        password="StrongPassword!2026",
        role=UserRole.VIEWER,
    )
    client = APIClient()
    client.force_authenticate(user=user)
    res = client.get("/api/v1/auth/roles/")
    assert res.status_code == 200
    codes = {r["code"] for r in res.json()["roles"]}
    assert codes == {
        "SUPER_ADMIN",
        "SECURITY_ADMIN",
        "SECURITY_ANALYST",
        "INCIDENT_MANAGER",
        "VIEWER",
    }
