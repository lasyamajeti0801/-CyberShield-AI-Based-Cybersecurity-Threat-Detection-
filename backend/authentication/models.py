"""Custom User, RBAC role definitions, session tracking, and password reset models."""
import uuid
from django.contrib.auth.models import AbstractUser
from django.db import models
from django.utils import timezone


class UserRole(models.TextChoices):
    SUPER_ADMIN = "SUPER_ADMIN", "Super Admin"
    SECURITY_ADMIN = "SECURITY_ADMIN", "Security Administrator"
    SECURITY_ANALYST = "SECURITY_ANALYST", "Security Analyst"
    INCIDENT_MANAGER = "INCIDENT_MANAGER", "Incident Manager"
    VIEWER = "VIEWER", "Read-only Viewer"


class User(AbstractUser):
    """Enterprise user account with CyberShield RBAC role."""

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    email = models.EmailField(unique=True)
    role = models.CharField(
        max_length=32,
        choices=UserRole.choices,
        default=UserRole.VIEWER,
        db_index=True,
    )
    department = models.CharField(max_length=100, blank=True, default="Security Operations")
    job_title = models.CharField(max_length=100, blank=True, default="")
    mfa_enabled = models.BooleanField(default=False)
    last_login_ip = models.GenericIPAddressField(null=True, blank=True)
    failed_login_attempts = models.PositiveIntegerField(default=0)
    is_locked = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    REQUIRED_FIELDS = ["email"]

    class Meta:
        ordering = ["-created_at"]

    def __str__(self) -> str:
        return f"{self.username} ({self.get_role_display()})"


class UserSession(models.Model):
    """Tracks authenticated JWT sessions for active session management and revocation."""

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name="sessions")
    token_jti = models.CharField(max_length=255, db_index=True)
    ip_address = models.GenericIPAddressField(null=True, blank=True)
    user_agent = models.CharField(max_length=512, blank=True, default="")
    device_label = models.CharField(max_length=128, blank=True, default="Web Browser")
    revoked = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)
    last_seen_at = models.DateTimeField(default=timezone.now)

    class Meta:
        ordering = ["-created_at"]

    def __str__(self) -> str:
        return f"Session {self.id} - {self.user.username}"


class PasswordResetToken(models.Model):
    """Time-limited password reset token stored as SHA-256 digest."""

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name="reset_tokens")
    token_hash = models.CharField(max_length=128, unique=True)
    expires_at = models.DateTimeField()
    used = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)

    def is_valid(self) -> bool:
        return not self.used and timezone.now() < self.expires_at
