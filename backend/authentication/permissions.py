"""Role-based access control permissions for CyberShield."""
from rest_framework import permissions
from .models import UserRole


def _has_role(user, allowed_roles: tuple[str, ...]) -> bool:
    if not user or not user.is_authenticated:
        return False
    if user.is_superuser:
        return True
    return getattr(user, "role", None) in allowed_roles


class IsSuperAdmin(permissions.BasePermission):
    def has_permission(self, request, view) -> bool:
        return _has_role(request.user, (UserRole.SUPER_ADMIN,))


class IsSecurityAdmin(permissions.BasePermission):
    def has_permission(self, request, view) -> bool:
        return _has_role(request.user, (UserRole.SUPER_ADMIN, UserRole.SECURITY_ADMIN))


class IsAnalystOrAbove(permissions.BasePermission):
    def has_permission(self, request, view) -> bool:
        return _has_role(
            request.user,
            (UserRole.SUPER_ADMIN, UserRole.SECURITY_ADMIN, UserRole.SECURITY_ANALYST),
        )


class IsIncidentManagerOrAbove(permissions.BasePermission):
    def has_permission(self, request, view) -> bool:
        return _has_role(
            request.user,
            (
                UserRole.SUPER_ADMIN,
                UserRole.SECURITY_ADMIN,
                UserRole.INCIDENT_MANAGER,
                UserRole.SECURITY_ANALYST,
            ),
        )


class ReadOnlyOrAnalyst(permissions.BasePermission):
    """Allow read access to all authenticated users; restrict writes to Analyst+."""

    def has_permission(self, request, view) -> bool:
        if not request.user or not request.user.is_authenticated:
            return False
        if request.method in permissions.SAFE_METHODS:
            return True
        return _has_role(
            request.user,
            (UserRole.SUPER_ADMIN, UserRole.SECURITY_ADMIN, UserRole.SECURITY_ANALYST),
        )


class ReadOnlyOrIncidentManager(permissions.BasePermission):
    """Allow read access to all authenticated users; restrict writes to Incident Manager+."""

    def has_permission(self, request, view) -> bool:
        if not request.user or not request.user.is_authenticated:
            return False
        if request.method in permissions.SAFE_METHODS:
            return True
        return _has_role(
            request.user,
            (
                UserRole.SUPER_ADMIN,
                UserRole.SECURITY_ADMIN,
                UserRole.INCIDENT_MANAGER,
                UserRole.SECURITY_ANALYST,
            ),
        )


class ReadOnlyOrSecurityAdmin(permissions.BasePermission):
    """Allow read access to all authenticated users; restrict writes to Security Admin+."""

    def has_permission(self, request, view) -> bool:
        if not request.user or not request.user.is_authenticated:
            return False
        if request.method in permissions.SAFE_METHODS:
            return True
        return _has_role(request.user, (UserRole.SUPER_ADMIN, UserRole.SECURITY_ADMIN))
