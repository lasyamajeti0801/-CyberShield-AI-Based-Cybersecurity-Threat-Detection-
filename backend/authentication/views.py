"""Authentication, JWT session, password reset, and user management views."""
import hashlib
import secrets
from datetime import timedelta
from django.utils import timezone
from rest_framework import generics, permissions, status, viewsets
from rest_framework.response import Response
from rest_framework.throttling import ScopedRateThrottle
from rest_framework.views import APIView
from rest_framework_simplejwt.tokens import RefreshToken
from rest_framework_simplejwt.views import TokenRefreshView

from audit.models import AuditCategory
from audit.services import record_audit
from .models import PasswordResetToken, User, UserRole, UserSession
from .permissions import IsSecurityAdmin
from .serializers import (
    AdminUserSerializer,
    LoginSerializer,
    PasswordResetConfirmSerializer,
    PasswordResetRequestSerializer,
    RegisterSerializer,
    UserSerializer,
    UserSessionSerializer,
)


def _client_ip(request) -> str | None:
    xff = request.META.get("HTTP_X_FORWARDED_FOR")
    if xff:
        return xff.split(",")[0].strip()
    return request.META.get("REMOTE_ADDR")


class RegisterView(generics.CreateAPIView):
    permission_classes = [permissions.AllowAny]
    throttle_classes = [ScopedRateThrottle]
    throttle_scope = "auth"
    serializer_class = RegisterSerializer

    def create(self, request, *args, **kwargs):
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        user = serializer.save()
        record_audit(
            action="user_registered",
            category=AuditCategory.AUTH,
            actor=user,
            target_type="User",
            target_id=str(user.id),
            ip_address=_client_ip(request),
        )
        return Response(
            {
                "message": "Account registered successfully.",
                "user": UserSerializer(user).data,
            },
            status=status.HTTP_201_CREATED,
        )


class LoginView(APIView):
    permission_classes = [permissions.AllowAny]
    throttle_classes = [ScopedRateThrottle]
    throttle_scope = "auth"

    def post(self, request):
        serializer = LoginSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        user = serializer.validated_data["user"]
        ip = _client_ip(request)
        user_agent = request.META.get("HTTP_USER_AGENT", "")[:512]

        refresh = RefreshToken.for_user(user)
        refresh["role"] = user.role
        refresh["username"] = user.username

        user.last_login = timezone.now()
        user.last_login_ip = ip
        user.save(update_fields=["last_login", "last_login_ip"])

        UserSession.objects.create(
            user=user,
            token_jti=str(refresh["jti"]),
            ip_address=ip,
            user_agent=user_agent,
            device_label=user_agent[:64] if user_agent else "API Client",
        )
        record_audit(
            action="user_login",
            category=AuditCategory.AUTH,
            actor=user,
            target_type="UserSession",
            target_id=str(refresh["jti"]),
            ip_address=ip,
            details={"device_label": user_agent[:64] if user_agent else "API Client"},
        )

        return Response(
            {
                "access": str(refresh.access_token),
                "refresh": str(refresh),
                "user": UserSerializer(user).data,
            }
        )


class LogoutView(APIView):
    permission_classes = [permissions.IsAuthenticated]

    def post(self, request):
        refresh_token = request.data.get("refresh")
        if refresh_token:
            try:
                token = RefreshToken(refresh_token)
                UserSession.objects.filter(
                    user=request.user, token_jti=str(token["jti"])
                ).update(revoked=True)
                token.blacklist()
            except Exception:
                return Response(
                    {"detail": "Invalid or expired refresh token."},
                    status=status.HTTP_400_BAD_REQUEST,
                )
        return Response({"message": "Logged out successfully."})


class CustomTokenRefreshView(TokenRefreshView):
    permission_classes = [permissions.AllowAny]


class MeView(generics.RetrieveUpdateAPIView):
    permission_classes = [permissions.IsAuthenticated]
    serializer_class = UserSerializer

    def get_object(self):
        return self.request.user


class PasswordResetRequestView(APIView):
    permission_classes = [permissions.AllowAny]
    throttle_classes = [ScopedRateThrottle]
    throttle_scope = "auth"

    def post(self, request):
        serializer = PasswordResetRequestSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        email = serializer.validated_data["email"]
        user = User.objects.filter(email__iexact=email, is_active=True).first()
        if user:
            raw_token = secrets.token_urlsafe(32)
            token_hash = hashlib.sha256(raw_token.encode("utf-8")).hexdigest()
            PasswordResetToken.objects.create(
                user=user,
                token_hash=token_hash,
                expires_at=timezone.now() + timedelta(minutes=30),
            )
        # Always return generic response to prevent account enumeration
        return Response(
            {"message": "If an account exists for that email, reset instructions have been issued."}
        )


class PasswordResetConfirmView(APIView):
    permission_classes = [permissions.AllowAny]
    throttle_classes = [ScopedRateThrottle]
    throttle_scope = "auth"

    def post(self, request):
        serializer = PasswordResetConfirmSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        raw_token = serializer.validated_data["token"]
        token_hash = hashlib.sha256(raw_token.encode("utf-8")).hexdigest()
        record = PasswordResetToken.objects.filter(token_hash=token_hash).first()
        if not record or not record.is_valid():
            return Response(
                {"detail": "Invalid or expired reset token."},
                status=status.HTTP_400_BAD_REQUEST,
            )
        user = record.user
        user.set_password(serializer.validated_data["new_password"])
        user.is_locked = False
        user.failed_login_attempts = 0
        user.save(update_fields=["password", "is_locked", "failed_login_attempts"])
        record.used = True
        record.save(update_fields=["used"])
        return Response({"message": "Password reset successful."})


class UserSessionListView(generics.ListAPIView):
    permission_classes = [permissions.IsAuthenticated]
    serializer_class = UserSessionSerializer

    def get_queryset(self):
        return UserSession.objects.filter(user=self.request.user)


class RevokeSessionView(APIView):
    permission_classes = [permissions.IsAuthenticated]

    def post(self, request, session_id):
        updated = UserSession.objects.filter(id=session_id, user=request.user).update(
            revoked=True
        )
        if not updated:
            return Response({"detail": "Session not found."}, status=status.HTTP_404_NOT_FOUND)
        return Response({"message": "Session revoked."})


class UserAdminViewSet(viewsets.ModelViewSet):
    """Centralized user and role management for Security Administrators and Super Admins."""

    queryset = User.objects.all()
    serializer_class = AdminUserSerializer
    permission_classes = [IsSecurityAdmin]
    filterset_fields = ["role", "is_active", "is_locked"]
    search_fields = ["username", "email", "first_name", "last_name", "department"]
    ordering_fields = ["created_at", "username", "role"]

class RoleMatrixView(APIView):
    """Return all 5 CyberShield RBAC roles and their operational scopes."""

    permission_classes = [permissions.IsAuthenticated]

    def get(self, request):
        scopes = {
            UserRole.SUPER_ADMIN: "Full platform, RBAC administration, settings, and SOC operations",
            UserRole.SECURITY_ADMIN: "User/role management, system settings, and all SOC operations",
            UserRole.SECURITY_ANALYST: "Monitoring, AI/ML models, XAI, alerts, incidents, assets, vulns, reports",
            UserRole.INCIDENT_MANAGER: "Incident lifecycle, notes, timelines, assignment, and resolution reports",
            UserRole.VIEWER: "Read-only access across dashboards, alerts, incidents, and analytics",
        }
        return Response(
            {
                "roles": [
                    {"code": code, "label": label, "scope": scopes.get(code, "")}
                    for code, label in UserRole.choices
                ]
            }
        )