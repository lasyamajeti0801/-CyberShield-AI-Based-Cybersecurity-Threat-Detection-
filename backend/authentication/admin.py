"""Django admin registration for authentication models."""
from django.contrib import admin
from django.contrib.auth.admin import UserAdmin as BaseUserAdmin
from .models import PasswordResetToken, User, UserSession


@admin.register(User)
class UserAdmin(BaseUserAdmin):
    list_display = ("username", "email", "role", "is_active", "is_locked", "last_login")
    list_filter = ("role", "is_active", "is_locked")
    fieldsets = BaseUserAdmin.fieldsets + (
        ("CyberShield RBAC", {"fields": ("role", "department", "job_title", "mfa_enabled", "is_locked")}),
    )


admin.site.register(UserSession)
admin.site.register(PasswordResetToken)
