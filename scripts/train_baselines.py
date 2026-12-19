"""Train and register baseline CyberShield ML/DL models on synthetic benchmark data."""
import os
import sys
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
BACKEND_DIR = REPO_ROOT / "backend"
sys.path.insert(0, str(REPO_ROOT))
sys.path.insert(0, str(BACKEND_DIR))

os.environ.setdefault("DJANGO_SETTINGS_MODULE", "cybershield.settings")

import django  # noqa: E402

django.setup()

from django.conf import settings  # noqa: E402
from machine_learning.evaluation.metrics import select_best_model_entry  # noqa: E402
from machine_learning.inference.registry import save_model_artifact  # noqa: E402
from machine_learning.preprocessing.datasets import generate_synthetic_network_dataset  # noqa: E402
from machine_learning.preprocessing.pipeline import prepare_train_test_data  # noqa: E402
from machine_learning.training.anomaly import train_and_evaluate_anomaly_models  # noqa: E402
from machine_learning.training.supervised import train_and_evaluate_supervised  # noqa: E402
from threats.models import MLModelVersion  # noqa: E402


def main() -> None:
    df = generate_synthetic_network_dataset(n_samples=600, seed=42)
    split = prepare_train_test_data(df, test_size=0.25, random_state=42)

    sup = train_and_evaluate_supervised(split)
    anom = train_and_evaluate_anomaly_models(split)

    saved_entries = []
    for task_type, bundle_map in (("INTRUSION", sup), ("ANOMALY", anom)):
        for algo_name, bundle in bundle_map.items():
            m = bundle["metrics"]
            manifest = save_model_artifact(
                name=f"cybershield_{algo_name}",
                version="v1",
                algorithm=algo_name,
                model=bundle["model"],
                scaler=split.scaler,
                metrics=m,
                dataset_name="SYNTHETIC_BENCHMARK",
                models_dir=settings.CYBERSHIELD_MODELS_DIR,
                background_sample=split.X_train[:60],
            )
            obj = MLModelVersion.objects.create(
                name=manifest["name"],
                version="v1",
                algorithm=algo_name,
                task_type=task_type,
                dataset_name="SYNTHETIC_BENCHMARK",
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
            saved_entries.append((obj, m))
            print(
                f"{task_type:9s} | {algo_name:20s} | acc={m['accuracy']:.4f} | f1={m['f1_score']:.4f} | fpr={m['false_positive_rate']:.4f} | latency={m['inference_latency_ms']:.4f}ms"
            )

    intrusion_list = [
        {"id": str(obj.id), "metrics": m} for obj, m in saved_entries if obj.task_type == "INTRUSION"
    ]
    best = select_best_model_entry(intrusion_list)
    if best:
        MLModelVersion.objects.filter(task_type="INTRUSION").update(is_active=False)
        MLModelVersion.objects.filter(id=best["id"]).update(is_active=True)
        print(f"Activated best intrusion model: {best['id']}")


if __name__ == "__main__":
    main()
