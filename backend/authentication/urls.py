"""URL routes for authentication, sessions, password reset, and user admin."""
from django.urls import include, path
from rest_framework.routers import DefaultRouter
from .views import (
    CustomTokenRefreshView,
    LoginView,
    LogoutView,
    MeView,
    PasswordResetConfirmView,
    PasswordResetRequestView,
    RegisterView,
    RoleMatrixView,
    RevokeSessionView,
    UserAdminViewSet,
    UserSessionListView,
)

router = DefaultRouter()
router.register(r"users", UserAdminViewSet, basename="admin-users")

urlpatterns = [
    path("register/", RegisterView.as_view(), name="auth-register"),
    path("login/", LoginView.as_view(), name="auth-login"),
    path("logout/", LogoutView.as_view(), name="auth-logout"),
    path("refresh/", CustomTokenRefreshView.as_view(), name="auth-refresh"),
    path("me/", MeView.as_view(), name="auth-me"),
    path("roles/", RoleMatrixView.as_view(), name="auth-roles"),
    path("password-reset/", PasswordResetRequestView.as_view(), name="auth-password-reset"),
    path(
        "password-reset/confirm/",
        PasswordResetConfirmView.as_view(),
        name="auth-password-reset-confirm",
    ),
    path("sessions/", UserSessionListView.as_view(), name="auth-sessions"),
    path("sessions/<uuid:session_id>/revoke/", RevokeSessionView.as_view(), name="auth-session-revoke"),
    path("", include(router.urls)),
]
