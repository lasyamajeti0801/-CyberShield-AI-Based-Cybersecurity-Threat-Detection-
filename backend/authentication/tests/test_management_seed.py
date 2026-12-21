"""Tests for the seed_cybershield management command."""
import pytest
from django.core.management import call_command
from authentication.models import User


@pytest.mark.django_db
def test_seed_cybershield_management_command():
    call_command("seed_cybershield")
    assert User.objects.filter(username="analyst").exists()
    assert User.objects.filter(username="superadmin").exists()
