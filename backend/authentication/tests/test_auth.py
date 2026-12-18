"""Comprehensive tests for authentication, JWT sessions, password reset, and RBAC."""
import hashlib
from datetime import timedelta
import pytest
from django.utils import timezone
from rest_framework.test import APIClient
from authentication.models import PasswordResetToken, User, UserRole


@pytest.mark.django_db
def test_register_defaults_to_viewer_role():
    client = APIClient()
    res = client.post(
        "/api/v1/auth/register/",
        {
            "username": "analyst_try",
            "email": "try@cybershield.local",
            "password": "StrongPassword!2026",
            "password_confirm": "StrongPassword!2026",
            "role": "SUPER_ADMIN",  # Attempted privilege escalation must be ignored
        },
        format="json",
    )
    assert res.status_code == 201
    user = User.objects.get(username="analyst_try")
    assert user.role == UserRole.VIEWER


@pytest.mark.django_db
def test_login_me_sessions_and_logout():
    user = User.objects.create_user(
        username="soc_analyst",
        email="analyst@cybershield.local",
        password="StrongPassword!2026",
        role=UserRole.SECURITY_ANALYST,
    )
    client = APIClient()
    login_res = client.post(
        "/api/v1/auth/login/",
        {"username": "analyst@cybershield.local", "password": "StrongPassword!2026"},
        format="json",
    )
    assert login_res.status_code == 200
    tokens = login_res.json()
    assert "access" in tokens and "refresh" in tokens

    client.credentials(HTTP_AUTHORIZATION=f"Bearer {tokens['access']}")
    me_res = client.get("/api/v1/auth/me/")
    assert me_res.status_code == 200
    assert me_res.json()["role"] == UserRole.SECURITY_ANALYST

    sess_res = client.get("/api/v1/auth/sessions/")
    assert sess_res.status_code == 200
    assert len(sess_res.json()["results"]) == 1
    session_id = sess_res.json()["results"][0]["id"]

    revoke_res = client.post(f"/api/v1/auth/sessions/{session_id}/revoke/")
    assert revoke_res.status_code == 200

    logout_res = client.post(
        "/api/v1/auth/logout/",
        {"refresh": tokens["refresh"]},
        format="json",
    )
    assert logout_res.status_code == 200
    user.refresh_from_db()
    assert user.sessions.filter(revoked=True).count() == 1


@pytest.mark.django_db
def test_rbac_admin_endpoints_enforced():
    viewer = User.objects.create_user(
        username="viewer1",
        email="v1@cybershield.local",
        password="StrongPassword!2026",
        role=UserRole.VIEWER,
    )
    sec_admin = User.objects.create_user(
        username="secadmin1",
        email="sa1@cybershield.local",
        password="StrongPassword!2026",
        role=UserRole.SECURITY_ADMIN,
    )
    client = APIClient()
    client.force_authenticate(user=viewer)
    assert client.get("/api/v1/auth/users/").status_code == 403

    client.force_authenticate(user=sec_admin)
    res = client.get("/api/v1/auth/users/")
    assert res.status_code == 200
    assert res.json()["count"] >= 2


@pytest.mark.django_db
def test_account_lockout_and_password_reset():
    user = User.objects.create_user(
        username="locked_user",
        email="locked@cybershield.local",
        password="OldPassword!2026",
    )
    client = APIClient()
    for _ in range(5):
        res = client.post(
            "/api/v1/auth/login/",
            {"username": "locked_user", "password": "WrongPassword!99"},
            format="json",
        )
        assert res.status_code == 400
    user.refresh_from_db()
    assert user.is_locked is True

    raw = "valid-reset-token-123"
    PasswordResetToken.objects.create(
        user=user,
        token_hash=hashlib.sha256(raw.encode()).hexdigest(),
        expires_at=timezone.now() + timedelta(minutes=15),
    )
    confirm = client.post(
        "/api/v1/auth/password-reset/confirm/",
        {"token": raw, "new_password": "NewStrongPassword!2026"},
        format="json",
    )
    assert confirm.status_code == 200
    user.refresh_from_db()
    assert user.is_locked is False
    assert user.check_password("NewStrongPassword!2026")
