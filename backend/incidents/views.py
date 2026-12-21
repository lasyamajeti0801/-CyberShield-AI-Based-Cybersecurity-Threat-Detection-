from django.db.models import Count
from django.utils import timezone
from rest_framework import status, viewsets
from rest_framework.decorators import action
from rest_framework.response import Response

from audit.models import AuditCategory
from audit.services import record_audit
from authentication.permissions import ReadOnlyOrIncidentManager
from .models import IncidentNote, IncidentStatus, IncidentTimelineEvent, SecurityIncident
from .serializers import IncidentNoteSerializer, SecurityIncidentSerializer


class SecurityIncidentViewSet(viewsets.ModelViewSet):
    queryset = (
        SecurityIncident.objects.select_related("assigned_to", "created_by")
        .prefetch_related("notes__author", "timeline__actor")
        .all()
    )
    serializer_class = SecurityIncidentSerializer
    permission_classes = [ReadOnlyOrIncidentManager]
    filterset_fields = ["priority", "status", "category", "assigned_to"]
    search_fields = ["title", "description", "affected_asset", "category"]
    ordering_fields = ["created_at", "updated_at", "priority", "status"]

    def perform_create(self, serializer):
        incident = serializer.save(created_by=self.request.user)
        IncidentTimelineEvent.objects.create(
            incident=incident,
            actor=self.request.user,
            event_type="CREATED",
            description=f"Incident created with priority {incident.priority}.",
        )
        record_audit(
            action="incident_created",
            category=AuditCategory.INCIDENT,
            actor=self.request.user,
            target_type="SecurityIncident",
            target_id=str(incident.id),
            details={"title": incident.title, "priority": incident.priority},
        )

    def perform_update(self, serializer):
        prev_status = serializer.instance.status
        prev_assignee = serializer.instance.assigned_to_id
        incident = serializer.save()

        if incident.status != prev_status:
            if incident.status in (IncidentStatus.RESOLVED, IncidentStatus.CLOSED) and not incident.resolved_at:
                incident.resolved_at = timezone.now()
                incident.save(update_fields=["resolved_at"])
            IncidentTimelineEvent.objects.create(
                incident=incident,
                actor=self.request.user,
                event_type="STATUS_CHANGED",
                description=f"Status changed from {prev_status} to {incident.status}.",
            )
        if incident.assigned_to_id != prev_assignee:
            assignee_name = incident.assigned_to.username if incident.assigned_to else "Unassigned"
            IncidentTimelineEvent.objects.create(
                incident=incident,
                actor=self.request.user,
                event_type="ASSIGNED",
                description=f"Assigned incident to {assignee_name}.",
            )
        record_audit(
            action="incident_updated",
            category=AuditCategory.INCIDENT,
            actor=self.request.user,
            target_type="SecurityIncident",
            target_id=str(incident.id),
            details={"status": incident.status, "priority": incident.priority},
        )

    @action(detail=True, methods=["post"])
    def add_note(self, request, pk=None):
        incident = self.get_object()
        content = (request.data.get("content") or "").strip()
        if not content:
            return Response({"detail": "Note content is required."}, status=status.HTTP_400_BAD_REQUEST)
        note = IncidentNote.objects.create(incident=incident, author=request.user, content=content)
        IncidentTimelineEvent.objects.create(
            incident=incident,
            actor=request.user,
            event_type="NOTE_ADDED",
            description="Investigation note added.",
        )
        return Response(IncidentNoteSerializer(note).data, status=status.HTTP_201_CREATED)

    @action(detail=True, methods=["post"])
    def resolve(self, request, pk=None):
        incident = self.get_object()
        incident.status = IncidentStatus.RESOLVED
        incident.resolution_report = request.data.get("resolution_report", incident.resolution_report)
        incident.resolved_at = timezone.now()
        incident.save(update_fields=["status", "resolution_report", "resolved_at"])
        IncidentTimelineEvent.objects.create(
            incident=incident,
            actor=request.user,
            event_type="RESOLVED",
            description="Incident marked resolved with resolution report.",
        )
        record_audit(
            action="incident_resolved",
            category=AuditCategory.INCIDENT,
            actor=request.user,
            target_type="SecurityIncident",
            target_id=str(incident.id),
        )
        refreshed = self.get_queryset().get(pk=incident.pk)
        return Response(SecurityIncidentSerializer(refreshed).data)

    @action(detail=False, methods=["get"])
    def summary(self, request):
        qs = SecurityIncident.objects.all()
        resolved = qs.filter(status__in=[IncidentStatus.RESOLVED, IncidentStatus.CLOSED]).count()
        total = qs.count()
        return Response(
            {
                "total": total,
                "open_or_active": total - resolved,
                "resolved_or_closed": resolved,
                "by_priority": list(qs.values("priority").annotate(count=Count("id"))),
                "by_status": list(qs.values("status").annotate(count=Count("id"))),
            }
        )