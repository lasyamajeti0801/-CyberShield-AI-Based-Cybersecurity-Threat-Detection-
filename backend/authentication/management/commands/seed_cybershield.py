"""Django management command to seed CyberShield enterprise demo data."""
from django.core.management.base import BaseCommand
from scripts.seed_data import seed_soc_entities, seed_users


class Command(BaseCommand):
    help = "Seed CyberShield with demo RBAC accounts and authorized sample telemetry."

    def handle(self, *args, **options):
        admin_user = seed_users()
        seed_soc_entities(admin_user)
        self.stdout.write(self.style.SUCCESS("CyberShield demo data seeded."))
