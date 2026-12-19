"""Tests for UBA, Risk Scoring, Dashboard Summary, and CSV/PDF Report generation."""
import pytest
from rest_framework.test import APIClient
from authentication.models import User, UserRole


@pytest.mark.django_db
def test_uba_risk_score_dashboard_and_reports():
    analyst = User.objects.create_user(
        username="soc_lead",
        email="lead@cybershield.local",
        password="StrongPassword!2026",
        role=UserRole.SECURITY_ANALYST,
    )
    client = APIClient()
    client.force_authenticate(user=analyst)

    # Baseline normal login
    uba_norm = client.post(
        "/api/v1/analytics/uba/analyze/",
        {
            "username": "jdoe",
            "source_ip": "10.1.1.5",
            "device_fingerprint": "MacBook-Chrome",
            "login_hour": 10,
            "failed_attempts": 0,
        },
        format="json",
    )
    assert uba_norm.status_code == 201
    assert uba_norm.json()["results"][0]["is_anomalous"] is False

    # Suspicious login: late hour, new IP, new device, failed attempts
    uba_anom = client.post(
        "/api/v1/analytics/uba/analyze/",
        {
            "username": "jdoe",
            "source_ip": "198.51.100.77",
            "device_fingerprint": "Unknown-Linux-CLI",
            "login_hour": 2,
            "failed_attempts": 6,
        },
        format="json",
    )
    assert uba_anom.status_code == 201
    res = uba_anom.json()["results"][0]
    assert res["is_anomalous"] is True
    assert "FAILED_LOGIN_SPIKE" in res["anomaly_flags"]
    assert "UNUSUAL_LOGIN_HOUR" in res["anomaly_flags"]

    risk_res = client.post("/api/v1/analytics/risk-score/")
    assert risk_res.status_code == 201
    assert 0.0 <= risk_res.json()["overall_score"] <= 100.0

    dash_res = client.get("/api/v1/analytics/dashboard/")
    assert dash_res.status_code == 200
    assert "kpis" in dash_res.json()

    rep_res = client.post(
        "/api/v1/reports/generate/",
        {"report_type": "WEEKLY", "title": "Weekly SOC Review"},
        format="json",
    )
    assert rep_res.status_code == 201
    rep_id = rep_res.json()["id"]

    csv_resp = client.get(f"/api/v1/reports/{rep_id}/export/?export_format=csv")
    assert csv_resp.status_code == 200
    assert b"Weekly SOC Review" in csv_resp.content

    pdf_resp = client.get(f"/api/v1/reports/{rep_id}/export/?export_format=pdf")
    assert pdf_resp.status_code == 200
    assert pdf_resp.content.startswith(b"%PDF")
