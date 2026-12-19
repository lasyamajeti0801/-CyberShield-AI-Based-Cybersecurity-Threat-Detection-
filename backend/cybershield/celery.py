"""Celery application configuration for asynchronous CyberShield tasks."""
import os
from celery import Celery

os.environ.setdefault("DJANGO_SETTINGS_MODULE", "cybershield.settings")

app = Celery("cybershield")
app.config_from_object("django.conf:settings", namespace="CELERY")
app.autodiscover_tasks()
