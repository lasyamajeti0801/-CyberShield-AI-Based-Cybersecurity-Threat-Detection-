"""Tests for incidents /summary/ priority and status breakdown endpoint."""
import pytest
from rest_framework.test import APIClient
from authentication.models import User, UserRole
from incidents.models import IncidentPriority, IncidentStatus, SecurityIncident


@pytest.mark.django_db
def test_incidents_summary_endpoint():
    mgr = User.objects.create_user(
        username="inc_sum",
        email="incsum@cybershield.local",
        password="StrongPassword!2026",
        role=UserRole.INCIDENT_MANAGER,
    )
    SecurityIncident.objects.create(
        title="Inc 1", description="Desc", priority=IncidentPriority.P1_CRITICAL, status=IncidentStatus.OPEN
    )
    SecurityIncident.objects.create(
        title="Inc 2", description="Desc", priority=IncidentPriority.P2_HIGH, status=IncidentStatus.RESOLVED
    )

    client = APIClient()
    client.force_authenticate(user=mgr)
    res = client.get("/api/v1/incidents/summary/")
    assert res.status_code == 200
    data = res.json()
    assert data["total"] == 2
    assert data["open_or_active"] == 1
    assert data["resolved_or_closed"] == 1
