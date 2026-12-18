"""Views for audit log inspection and system settings management."""
from rest_framework import generics, viewsets
from authentication.permissions import IsAnalystOrAbove, ReadOnlyOrSecurityAdmin
from .models import AuditCategory, AuditLog, SystemConfiguration
from .serializers import AuditLogSerializer, SystemConfigurationSerializer
from .services import record_audit


class AuditLogViewSet(viewsets.ReadOnlyModelViewSet):
    queryset = AuditLog.objects.all()
    serializer_class = AuditLogSerializer
    permission_classes = [IsAnalystOrAbove]
    filterset_fields = ["category", "status", "actor_username"]
    search_fields = ["action", "actor_username", "target_type", "target_id"]
    ordering_fields = ["created_at", "category", "action"]


class SystemConfigurationView(generics.RetrieveUpdateAPIView):
    serializer_class = SystemConfigurationSerializer
    permission_classes = [ReadOnlyOrSecurityAdmin]

    def get_object(self):
        return SystemConfiguration.get_solo()

    def perform_update(self, serializer):
        instance = serializer.save(updated_by=self.request.user)
        record_audit(
            action="system_configuration_updated",
            category=AuditCategory.CONFIG,
            actor=self.request.user,
            target_type="SystemConfiguration",
            target_id=str(instance.id),
            ip_address=self.request.META.get("REMOTE_ADDR"),
            details=serializer.validated_data,
        )
