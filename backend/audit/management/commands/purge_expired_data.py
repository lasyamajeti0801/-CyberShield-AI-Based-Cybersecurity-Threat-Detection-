"""Django management command to enforce telemetry data retention."""
from django.core.management.base import BaseCommand
from audit.tasks import purge_expired_telemetry


class Command(BaseCommand):
    help = "Purge expired network traffic and anomaly telemetry older than retention days."

    def add_arguments(self, parser):
        parser.add_argument("--days", type=int, default=None, help="Override retention days")

    def handle(self, *args, **options):
        summary = purge_expired_telemetry(retention_days=options["days"])
        self.stdout.write(self.style.SUCCESS(f"Purge complete: {summary}"))
