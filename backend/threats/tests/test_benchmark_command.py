"""Tests for the benchmark_models management command."""
import io
import pytest
from django.core.management import call_command


@pytest.mark.django_db
def test_benchmark_models_management_command():
    out = io.StringIO()
    call_command("benchmark_models", samples=160, stdout=out)
    text = out.getvalue()
    assert "random_forest:" in text
    assert "logistic_regression:" in text
    assert "decision_tree:" in text
