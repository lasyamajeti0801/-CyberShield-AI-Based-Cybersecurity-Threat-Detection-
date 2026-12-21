"""Custom enterprise password complexity validator for CyberShield."""
import re
from django.core.exceptions import ValidationError


class CyberShieldPasswordValidator:
    """Require uppercase, lowercase, digit, and special character in passwords."""

    def validate(self, password: str, user=None) -> None:
        errors = []
        if not re.search(r"[A-Z]", password):
            errors.append("Password must contain at least one uppercase letter.")
        if not re.search(r"[a-z]", password):
            errors.append("Password must contain at least one lowercase letter.")
        if not re.search(r"\d", password):
            errors.append("Password must contain at least one digit.")
        if not re.search(r"[!@#$%^&*()_+\-=\[\]{};':\"\\|,.<>/?]", password):
            errors.append("Password must contain at least one special character.")
        if errors:
            raise ValidationError(errors)

    def get_help_text(self) -> str:
        return "Password must include uppercase, lowercase, digit, and special character."
