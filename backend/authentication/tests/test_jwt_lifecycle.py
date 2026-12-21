"""JWT refresh rotation and token blacklist verification tests."""
import pytest
from rest_framework.test import APIClient
from authentication.models import User, UserRole


@pytest.mark.django_db
def test_jwt_refresh_rotation_blacklists_old_token():
    User.objects.create_user(
        username="jwt_user",
        email="jwt@cybershield.local",
        password="StrongPassword!2026",
        role=UserRole.SECURITY_ANALYST,
    )
    client = APIClient()
    login_res = client.post(
        "/api/v1/auth/login/",
        {"username": "jwt_user", "password": "StrongPassword!2026"},
        format="json",
    )
    assert login_res.status_code == 200
    old_refresh = login_res.json()["refresh"]

    rot_res = client.post("/api/v1/auth/refresh/", {"refresh": old_refresh}, format="json")
    assert rot_res.status_code == 200
    assert "access" in rot_res.json()

    # Old refresh token must be rejected after rotation
    reuse_res = client.post("/api/v1/auth/refresh/", {"refresh": old_refresh}, format="json")
    assert reuse_res.status_code == 401
