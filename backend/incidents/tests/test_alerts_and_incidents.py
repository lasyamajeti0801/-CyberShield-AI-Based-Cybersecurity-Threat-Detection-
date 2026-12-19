"""Tests for alerts lifecycle, WebSocket routing, and incident workflows."""
import pytest
from rest_framework.test import APIClient
from authentication.models import User, UserRole


@pytest.mark.django_db
def test_alert_lifecycle_create_acknowledge_resolve():
    analyst = User.objects.create_user(
        username="alert_op",
        email="alert@cybershield.local",
        password="StrongPassword!2026",
        role=UserRole.SECURITY_ANALYST,
    )
    client = APIClient()
    client.force_authenticate(user=analyst)

    create_res = client.post(
        "/api/v1/alerts/",
        {
            "title": "SYN Flood Indicator on Edge Gateway",
            "category": "DOS_INDICATOR",
            "severity": "CRITICAL",
            "source_ip": "10.0.0.210",
            "target_asset": "fw-edge-01",
            "confidence_score": 0.94,
        },
        format="json",
    )
    assert create_res.status_code == 201
    alert_id = create_res.json()["id"]

    ack_res = client.post(f"/api/v1/alerts/{alert_id}/acknowledge/")
    assert ack_res.status_code == 200
    assert ack_res.json()["status"] == "ACKNOWLEDGED"

    res_res = client.post(
        f"/api/v1/alerts/{alert_id}/resolve/",
        {"resolution_note": "Rate-limited source subnet."},
        format="json",
    )
    assert res_res.status_code == 200
    assert res_res.json()["status"] == "RESOLVED"


@pytest.mark.django_db
def test_incident_workflow_notes_timeline_and_resolution():
    manager = User.objects.create_user(
        username="inc_mgr",
        email="im@cybershield.local",
        password="StrongPassword!2026",
        role=UserRole.INCIDENT_MANAGER,
    )
    client = APIClient()
    client.force_authenticate(user=manager)

    inc_res = client.post(
        "/api/v1/incidents/",
        {
            "title": "Repeated SSH Brute Force",
            "description": "Detected 30 failed login attempts against bastion-01.",
            "priority": "P1",
            "affected_asset": "bastion-01",
        },
        format="json",
    )
    assert inc_res.status_code == 201
    inc_id = inc_res.json()["id"]

    note_res = client.post(
        f"/api/v1/incidents/{inc_id}/add_note/",
        {"content": "Verified failed logins originated from unauthorized lab host."},
        format="json",
    )
    assert note_res.status_code == 201

    resolve_res = client.post(
        f"/api/v1/incidents/{inc_id}/resolve/",
        {"resolution_report": "Blocked source IP and rotated bastion SSH keys."},
        format="json",
    )
    assert resolve_res.status_code == 200
    data = resolve_res.json()
    assert data["status"] == "RESOLVED"
    assert len(data["notes"]) == 1
    assert len(data["timeline"]) >= 3
