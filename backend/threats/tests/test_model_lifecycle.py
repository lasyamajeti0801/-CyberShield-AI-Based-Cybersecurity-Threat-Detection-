"""Tests for MLModelVersion activation switching and empty payload handling."""
import pytest
from rest_framework.test import APIClient
from authentication.models import User, UserRole


@pytest.mark.django_db
def test_model_activation_switching_and_empty_detect(tmp_path, settings):
    settings.CYBERSHIELD_MODELS_DIR = tmp_path
    analyst = User.objects.create_user(
        username="ml_life",
        email="mllife@cybershield.local",
        password="StrongPassword!2026",
        role=UserRole.SECURITY_ANALYST,
    )
    client = APIClient()
    client.force_authenticate(user=analyst)

    train = client.post(
        "/api/v1/threats/models/train/",
        {"algorithms": ["random_forest", "decision_tree"]},
        format="json",
    )
    assert train.status_code == 201
    models = train.json()["trained_models"]
    second_id = models[1]["id"]

    act = client.post(f"/api/v1/threats/models/{second_id}/activate/")
    assert act.status_code == 200
    assert act.json()["is_active"] is True

    empty_det = client.post("/api/v1/threats/detect/", {"records": []}, format="json")
    assert empty_det.status_code == 400
