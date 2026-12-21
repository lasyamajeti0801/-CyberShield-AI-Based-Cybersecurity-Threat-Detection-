"""Celery tasks for asynchronous CyberShield ML model training."""
from typing import List
from celery import shared_task
from django.conf import settings
from machine_learning.inference.registry import save_model_artifact
from machine_learning.preprocessing.datasets import generate_synthetic_network_dataset
from machine_learning.preprocessing.pipeline import prepare_train_test_data
from machine_learning.training.supervised import train_and_evaluate_supervised
from .models import MLModelVersion


@shared_task(name="threats.train_models_async")
def train_models_async_task(
    algorithms: List[str] | None = None,
    n_samples: int = 320,
    dataset_name: str = "CELERY_SYNTHETIC",
) -> List[str]:
    """Train supervised intrusion models asynchronously and persist MLModelVersion rows."""
    selected = algorithms or ["random_forest"]
    df = generate_synthetic_network_dataset(n_samples=n_samples, seed=42)
    split = prepare_train_test_data(df, test_size=0.25, random_state=42)
    results = train_and_evaluate_supervised(split, algorithms=selected)

    created_ids: List[str] = []
    ver = f"v{MLModelVersion.objects.count() + 1}"
    for algo, bundle in results.items():
        m = bundle["metrics"]
        manifest = save_model_artifact(
            name=f"cybershield_{algo}",
            version=ver,
            algorithm=algo,
            model=bundle["model"],
            scaler=split.scaler,
            metrics=m,
            dataset_name=dataset_name,
            models_dir=settings.CYBERSHIELD_MODELS_DIR,
            background_sample=split.X_train[:40],
        )
        obj = MLModelVersion.objects.create(
            name=manifest["name"],
            version=ver,
            algorithm=algo,
            task_type="INTRUSION",
            dataset_name=dataset_name,
            artifact_path=manifest["artifact_path"],
            accuracy=m["accuracy"],
            precision=m["precision"],
            recall=m["recall"],
            f1_score=m["f1_score"],
            roc_auc=m["roc_auc"],
            false_positive_rate=m["false_positive_rate"],
            inference_latency_ms=m["inference_latency_ms"],
            confusion_matrix=m["confusion_matrix"],
            is_active=False,
        )
        created_ids.append(str(obj.id))
    return created_ids
