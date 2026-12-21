"""Tests for incident assignment, priority updates, and timeline events."""
import pytest
from rest_framework.test import APIClient
from authentication.models import User, UserRole


@pytest.mark.django_db
def test_incident_assignment_and_status_timeline():
    mgr = User.objects.create_user(
        username="inc_lead",
        email="inclead@cybershield.local",
        password="StrongPassword!2026",
        role=UserRole.INCIDENT_MANAGER,
    )
    analyst = User.objects.create_user(
        username="inc_assignee",
        email="incass@cybershield.local",
        password="StrongPassword!2026",
        role=UserRole.SECURITY_ANALYST,
    )
    client = APIClient()
    client.force_authenticate(user=mgr)

    create_res = client.post(
        "/api/v1/incidents/",
        {"title": "Botnet C2 Traffic", "description": "Outbound C2 beacon.", "priority": "P2"},
        format="json",
    )
    assert create_res.status_code == 201
    inc_id = create_res.json()["id"]

    patch_res = client.patch(
        f"/api/v1/incidents/{inc_id}/",
        {"status": "INVESTIGATING", "priority": "P1", "assigned_to": str(analyst.id)},
        format="json",
    )
    assert patch_res.status_code == 200
    data = patch_res.json()
    assert data["priority"] == "P1"
    assert data["assigned_to_username"] == "inc_assignee"
    event_types = {e["event_type"] for e in data["timeline"]}
    assert {"CREATED", "STATUS_CHANGED", "ASSIGNED"}.issubset(event_types)
