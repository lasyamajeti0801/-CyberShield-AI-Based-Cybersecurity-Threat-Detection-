"""Audit logging utilities with automatic sensitive-field redaction."""
from typing import Any
from .models import AuditCategory, AuditLog

SENSITIVE_KEYS = {
    "password",
    "new_password",
    "password_confirm",
    "token",
    "access",
    "refresh",
    "secret",
    "api_key",
    "authorization",
}


def redact_sensitive(data: Any) -> Any:
    """Recursively redact sensitive fields before persisting audit payloads."""
    if isinstance(data, dict):
        sanitized = {}
        for k, v in data.items():
            if any(s in str(k).lower() for s in SENSITIVE_KEYS):
                sanitized[k] = "[REDACTED]"
            else:
                sanitized[k] = redact_sensitive(v)
        return sanitized
    if isinstance(data, list):
        return [redact_sensitive(item) for item in data]
    return data


def record_audit(
    *,
    action: str,
    category: str = AuditCategory.ADMIN,
    actor=None,
    actor_username: str | None = None,
    target_type: str = "",
    target_id: str = "",
    ip_address: str | None = None,
    status: str = "SUCCESS",
    details: dict | None = None,
) -> AuditLog:
    """Create a redacted AuditLog record."""
    resolved_user = actor if getattr(actor, "is_authenticated", False) else None
    resolved_name = actor_username or (resolved_user.username if resolved_user else "system")
    return AuditLog.objects.create(
        actor=resolved_user,
        actor_username=resolved_name,
        category=category,
        action=action,
        target_type=target_type,
        target_id=str(target_id) if target_id else "",
        ip_address=ip_address,
        status=status,
        details=redact_sensitive(details or {}),
    )
