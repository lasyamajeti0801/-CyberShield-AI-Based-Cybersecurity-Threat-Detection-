"""Views for audit log inspection, CSV compliance export, and system settings management."""
import csv
import io
from django.http import HttpResponse
from rest_framework import generics, viewsets
from rest_framework.decorators import action
from authentication.permissions import IsAnalystOrAbove, ReadOnlyOrSecurityAdmin
from reports.utils import sanitize_csv_cell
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

    @action(detail=False, methods=["get"])
    def export(self, request):
        buf = io.StringIO()
        writer = csv.writer(buf)
        writer.writerow(["Timestamp", "Actor", "Category", "Action", "Target Type", "Target ID", "Status"])
        for row in self.filter_queryset(self.get_queryset())[:2000]:
            writer.writerow(
                [
                    row.created_at.isoformat(),
                    sanitize_csv_cell(row.actor_username),
                    sanitize_csv_cell(row.category),
                    sanitize_csv_cell(row.action),
                    sanitize_csv_cell(row.target_type),
                    sanitize_csv_cell(row.target_id),
                    sanitize_csv_cell(row.status),
                ]
            )
        resp = HttpResponse(buf.getvalue(), content_type="text/csv")
        resp["Content-Disposition"] = 'attachment; filename="cybershield_audit_logs.csv"'
        return resp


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