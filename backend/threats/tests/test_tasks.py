"""Tests for threats Celery async model training task."""
import pytest
from threats.models import MLModelVersion
from threats.tasks import train_models_async_task


@pytest.mark.django_db
def test_train_models_async_task(tmp_path, settings):
    settings.CYBERSHIELD_MODELS_DIR = tmp_path
    ids = train_models_async_task.apply(args=(["logistic_regression"], 200, "TASK_TEST")).get()
    assert len(ids) == 1
    assert MLModelVersion.objects.filter(id=ids[0], dataset_name="TASK_TEST").exists()
