"""Tests for CyberShieldPasswordValidator."""
import pytest
from django.core.exceptions import ValidationError
from authentication.validators import CyberShieldPasswordValidator


def test_password_validator_rejects_weak_passwords():
    validator = CyberShieldPasswordValidator()
    with pytest.raises(ValidationError):
        validator.validate("alllowercase123")
    with pytest.raises(ValidationError):
        validator.validate("NoSpecialChar123")


def test_password_validator_accepts_strong_password():
    validator = CyberShieldPasswordValidator()
    validator.validate("CyberShield!2026")
