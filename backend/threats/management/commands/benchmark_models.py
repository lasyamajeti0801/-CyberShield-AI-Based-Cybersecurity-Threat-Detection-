"""Django management command to benchmark CyberShield supervised ML models."""
from django.core.management.base import BaseCommand
from machine_learning.preprocessing.datasets import generate_synthetic_network_dataset
from machine_learning.preprocessing.pipeline import prepare_train_test_data
from machine_learning.training.supervised import train_and_evaluate_supervised


class Command(BaseCommand):
    help = "Benchmark supervised ML models and print measured evaluation metrics."

    def add_arguments(self, parser):
        parser.add_argument("--samples", type=int, default=240)

    def handle(self, *args, **options):
        df = generate_synthetic_network_dataset(n_samples=options["samples"], seed=42)
        split = prepare_train_test_data(df, test_size=0.25, random_state=42)
        results = train_and_evaluate_supervised(
            split, algorithms=["random_forest", "logistic_regression", "decision_tree"]
        )
        for algo, bundle in results.items():
            m = bundle["metrics"]
            self.stdout.write(
                f"{algo}: acc={m['accuracy']:.4f} f1={m['f1_score']:.4f} latency={m['inference_latency_ms']:.4f}ms"
            )
