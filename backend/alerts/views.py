from django.db.models import Count
from django.utils import timezone
from rest_framework import status, viewsets
from rest_framework.decorators import action
from rest_framework.response import Response

from audit.models import AuditCategory
from audit.services import record_audit
from authentication.permissions import ReadOnlyOrAnalyst
from .consumers import broadcast_alert
from .models import AlertStatus, SecurityAlert
from .serializers import SecurityAlertSerializer


class SecurityAlertViewSet(viewsets.ModelViewSet):
    queryset = SecurityAlert.objects.select_related("acknowledged_by", "resolved_by").all()
    serializer_class = SecurityAlertSerializer
    permission_classes = [ReadOnlyOrAnalyst]
    filterset_fields = ["severity", "status", "category"]
    search_fields = ["title", "description", "source_ip", "target_asset", "category"]
    ordering_fields = ["created_at", "severity", "status", "confidence_score"]

    def perform_create(self, serializer):
        alert = serializer.save()
        data = SecurityAlertSerializer(alert).data
        broadcast_alert(data)
        record_audit(
            action="alert_created",
            category=AuditCategory.ALERT,
            actor=self.request.user,
            target_type="SecurityAlert",
            target_id=str(alert.id),
            details={"severity": alert.severity, "title": alert.title},
        )

    @action(detail=False, methods=["get"])
    def summary(self, request):
        qs = SecurityAlert.objects.all()
        return Response(
            {
                "total": qs.count(),
                "by_severity": list(qs.values("severity").annotate(count=Count("id"))),
                "by_status": list(qs.values("status").annotate(count=Count("id"))),
            }
        )

    @action(detail=False, methods=["post"])
    def bulk_action(self, request):
        ids = request.data.get("ids") or []
        act = str(request.data.get("action", "")).lower()
        if not ids or act not in ("acknowledge", "resolve"):
            return Response(
                {"detail": "Provide 'ids' list and action ('acknowledge' or 'resolve')."},
                status=status.HTTP_400_BAD_REQUEST,
            )
        now = timezone.now()
        if act == "acknowledge":
            updated = SecurityAlert.objects.filter(id__in=ids).update(
                status=AlertStatus.ACKNOWLEDGED,
                acknowledged_by=request.user,
                acknowledged_at=now,
            )
        else:
            updated = SecurityAlert.objects.filter(id__in=ids).update(
                status=AlertStatus.RESOLVED,
                resolved_by=request.user,
                resolved_at=now,
                resolution_note=request.data.get("resolution_note", "Bulk resolved via SOC console."),
            )
        record_audit(
            action=f"alerts_bulk_{act}",
            category=AuditCategory.ALERT,
            actor=request.user,
            target_type="SecurityAlert",
            target_id=str(updated),
        )
        return Response({"updated": updated, "action": act})

    @action(detail=True, methods=["post"])
    def acknowledge(self, request, pk=None):
        alert = self.get_object()
        alert.status = AlertStatus.ACKNOWLEDGED
        alert.acknowledged_by = request.user
        alert.acknowledged_at = timezone.now()
        alert.save(update_fields=["status", "acknowledged_by", "acknowledged_at"])
        data = SecurityAlertSerializer(alert).data
        broadcast_alert(data)
        record_audit(
            action="alert_acknowledged",
            category=AuditCategory.ALERT,
            actor=request.user,
            target_type="SecurityAlert",
            target_id=str(alert.id),
        )
        return Response(data)

    @action(detail=True, methods=["post"])
    def resolve(self, request, pk=None):
        alert = self.get_object()
        alert.status = AlertStatus.RESOLVED
        alert.resolved_by = request.user
        alert.resolved_at = timezone.now()
        alert.resolution_note = request.data.get("resolution_note", alert.resolution_note)
        alert.save(update_fields=["status", "resolved_by", "resolved_at", "resolution_note"])
        data = SecurityAlertSerializer(alert).data
        broadcast_alert(data)
        record_audit(
            action="alert_resolved",
            category=AuditCategory.ALERT,
            actor=request.user,
            target_type="SecurityAlert",
            target_id=str(alert.id),
        )
        return Response(data)