"""RBAC matrix tests across all 5 CyberShield enterprise user roles."""
import pytest
from rest_framework.test import APIClient
from authentication.models import User, UserRole


@pytest.mark.django_db
@pytest.mark.parametrize(
    "role,can_admin_users,can_write_alerts,can_write_incidents",
    [
        (UserRole.SUPER_ADMIN, True, True, True),
        (UserRole.SECURITY_ADMIN, True, True, True),
        (UserRole.SECURITY_ANALYST, False, True, True),
        (UserRole.INCIDENT_MANAGER, False, False, True),
        (UserRole.VIEWER, False, False, False),
    ],
)
def test_five_role_rbac_permission_matrix(role, can_admin_users, can_write_alerts, can_write_incidents):
    user = User.objects.create_user(
        username=f"user_{role.lower()}",
        email=f"{role.lower()}@cybershield.local",
        password="StrongPassword!2026",
        role=role,
    )
    client = APIClient()
    client.force_authenticate(user=user)

    users_res = client.get("/api/v1/auth/users/")
    assert users_res.status_code == (200 if can_admin_users else 403)

    alert_res = client.post(
        "/api/v1/alerts/",
        {"title": f"Test Alert {role}", "severity": "MEDIUM"},
        format="json",
    )
    assert alert_res.status_code == (201 if can_write_alerts else 403)

    inc_res = client.post(
        "/api/v1/incidents/",
        {"title": f"Test Incident {role}", "description": "Matrix verification"},
        format="json",
    )
    assert inc_res.status_code == (201 if can_write_incidents else 403)
