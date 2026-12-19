"""Tests for AI intrusion detection, model training, XAI, phishing, malware, and anomaly scoring."""
import pytest
from rest_framework.test import APIClient
from authentication.models import User, UserRole


@pytest.mark.django_db
def test_intrusion_detection_training_and_explainability(tmp_path, settings):
    settings.CYBERSHIELD_MODELS_DIR = tmp_path
    analyst = User.objects.create_user(
        username="ml_analyst",
        email="ml@cybershield.local",
        password="StrongPassword!2026",
        role=UserRole.SECURITY_ANALYST,
    )
    client = APIClient()
    client.force_authenticate(user=analyst)

    train_res = client.post(
        "/api/v1/threats/models/train/",
        {"algorithms": ["random_forest", "logistic_regression"]},
        format="json",
    )
    assert train_res.status_code == 201
    models = train_res.json()["trained_models"]
    assert len(models) == 2

    detect_res = client.post(
        "/api/v1/threats/detect/",
        {
            "records": [
                {
                    "source_ip": "10.0.0.99",
                    "destination_ip": "172.16.0.5",
                    "protocol": "TCP",
                    "duration": 0.2,
                    "src_bytes": 68000,
                    "dst_bytes": 100,
                    "packet_count": 900,
                    "syn_flag_count": 420,
                    "ack_flag_count": 2,
                    "dst_port": 80,
                }
            ]
        },
        format="json",
    )
    assert detect_res.status_code == 201
    assert len(detect_res.json()["detections"]) == 1

    explain_res = client.post(
        "/api/v1/threats/explain/",
        {
            "method": "both",
            "record": {
                "duration": 0.2,
                "protocol": "TCP",
                "src_bytes": 68000,
                "dst_bytes": 100,
                "packet_count": 900,
                "syn_flag_count": 420,
                "ack_flag_count": 2,
                "dst_port": 80,
            },
        },
        format="json",
    )
    assert explain_res.status_code == 200
    exp = explain_res.json()
    assert exp["shap_attributions"] is not None
    assert exp["lime_attributions"] is not None
    assert len(exp["model_limitations"]) > 0


@pytest.mark.django_db
def test_phishing_malware_and_anomaly_endpoints(tmp_path, settings):
    settings.CYBERSHIELD_MODELS_DIR = tmp_path
    analyst = User.objects.create_user(
        username="soc_op",
        email="op@cybershield.local",
        password="StrongPassword!2026",
        role=UserRole.SECURITY_ANALYST,
    )
    client = APIClient()
    client.force_authenticate(user=analyst)

    phish_res = client.post(
        "/api/v1/threats/phishing/analyze/",
        {
            "url": "http://192.168.10.22/verify-login-secure-update.tk",
            "email_text": "Urgent action required: verify your account within 24 hours.",
        },
        format="json",
    )
    assert phish_res.status_code == 201
    assert phish_res.json()["risk_category"] in ("HIGH", "CRITICAL")

    mal_res = client.post(
        "/api/v1/threats/malware/classify/",
        {
            "file_name": "updater_packed.exe",
            "file_extension": ".exe",
            "file_size_bytes": 45000,
            "entropy": 7.75,
            "imported_dlls_count": 24,
            "suspicious_api_count": 11,
            "section_count": 8,
            "has_signature": False,
        },
        format="json",
    )
    assert mal_res.status_code == 201
    assert mal_res.json()["risk_category"] in ("HIGH", "CRITICAL")

    anom_res = client.post(
        "/api/v1/anomalies/detect/",
        {
            "detector_type": "statistical_zscore",
            "threshold": 0.45,
            "records": [
                {
                    "source_ip": "10.0.5.77",
                    "duration": 0.1,
                    "protocol": "TCP",
                    "src_bytes": 95000,
                    "dst_bytes": 50,
                    "packet_count": 1500,
                    "syn_flag_count": 600,
                    "dst_port": 80,
                }
            ],
        },
        format="json",
    )
    assert anom_res.status_code == 201
    assert anom_res.json()["events"][0]["is_anomaly"] is True

    hist_res = client.get("/api/v1/anomalies/history/")
    assert hist_res.status_code == 200
    assert hist_res.json()["total_analyzed"] == 1
