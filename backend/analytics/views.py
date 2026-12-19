"""Views for SOC Dashboard summary, User Behavior Analytics (UBA), and Risk Scoring."""
from django.db.models import Count
from django.db.models.functions import TruncDate
from rest_framework import permissions, status, viewsets
from rest_framework.response import Response
from rest_framework.views import APIView

from alerts.models import AlertSeverity, SecurityAlert
from audit.models import AuditLog
from authentication.permissions import ReadOnlyOrAnalyst
from incidents.models import IncidentStatus, SecurityIncident
from monitoring.models import NetworkTrafficLog
from threats.models import MLModelVersion, ThreatDetectionEvent
from .models import SecurityRiskSnapshot, UserBehaviorRecord
from .serializers import SecurityRiskSnapshotSerializer, UserBehaviorRecordSerializer
from .services import calculate_security_risk_score, evaluate_uba_record


class DashboardSummaryView(APIView):
    """Unified SOC dashboard telemetry matching all Module 2 KPIs."""

    permission_classes = [permissions.IsAuthenticated]

    def get(self, request):
        total_events = NetworkTrafficLog.objects.count()
        detected_threats = ThreatDetectionEvent.objects.filter(prediction="THREAT").count()
        critical_alerts = SecurityAlert.objects.filter(severity=AlertSeverity.CRITICAL).count()
        active_incidents = SecurityIncident.objects.exclude(
            status__in=[IncidentStatus.RESOLVED, IncidentStatus.CLOSED]
        ).count()
        resolved_incidents = SecurityIncident.objects.filter(
            status__in=[IncidentStatus.RESOLVED, IncidentStatus.CLOSED]
        ).count()

        risk_summary = calculate_security_risk_score(persist=False)

        severity_dist = list(
            SecurityAlert.objects.values("severity").annotate(count=Count("id")).order_by("-count")
        )
        threat_trends = list(
            ThreatDetectionEvent.objects.annotate(day=TruncDate("created_at"))
            .values("day", "prediction")
            .annotate(count=Count("id"))
            .order_by("day")[:30]
        )
        recent_activities = list(
            AuditLog.objects.values("id", "actor_username", "category", "action", "status", "created_at")[:10]
        )
        model_metrics = list(
            MLModelVersion.objects.values(
                "id",
                "name",
                "algorithm",
                "version",
                "task_type",
                "accuracy",
                "precision",
                "recall",
                "f1_score",
                "roc_auc",
                "false_positive_rate",
                "inference_latency_ms",
                "is_active",
            )[:12]
        )

        return Response(
            {
                "kpis": {
                    "total_monitored_events": total_events,
                    "detected_threats": detected_threats,
                    "critical_alerts": critical_alerts,
                    "active_incidents": active_incidents,
                    "resolved_incidents": resolved_incidents,
                    "network_risk_score": risk_summary["overall_score"],
                    "risk_level": risk_summary["risk_level"],
                },
                "risk_breakdown": risk_summary,
                "threat_severity_distribution": severity_dist,
                "detection_trends": [
                    {
                        "date": str(t["day"]) if t["day"] else "",
                        "prediction": t["prediction"],
                        "count": t["count"],
                    }
                    for t in threat_trends
                ],
                "recent_activities": recent_activities,
                "model_performance_metrics": model_metrics,
            }
        )


class UserBehaviorRecordViewSet(viewsets.ReadOnlyModelViewSet):
    queryset = UserBehaviorRecord.objects.all()
    serializer_class = UserBehaviorRecordSerializer
    permission_classes = [ReadOnlyOrAnalyst]
    filterset_fields = ["is_anomalous", "username"]
    search_fields = ["username", "source_ip", "device_fingerprint", "location"]


class UBAAnalyzeView(APIView):
    """Ingest and score authorized authentication records for abnormal user behavior."""

    permission_classes = [ReadOnlyOrAnalyst]

    def post(self, request):
        records = request.data.get("records")
        if not isinstance(records, list):
            records = [request.data] if isinstance(request.data, dict) else []
        if not records:
            return Response({"detail": "Provide authentication records."}, status=status.HTTP_400_BAD_REQUEST)

        created = []
        for rec in records[:200]:
            eval_res = evaluate_uba_record(rec)
            obj = UserBehaviorRecord.objects.create(
                username=str(rec.get("username", "unknown")),
                source_ip=str(rec.get("source_ip", "10.0.0.1")),
                device_fingerprint=str(rec.get("device_fingerprint", "Workstation-Browser")),
                location=str(rec.get("location", "Enterprise-HQ")),
                login_hour=int(rec.get("login_hour", 10)),
                failed_attempts=int(rec.get("failed_attempts", 0)),
                uba_risk_score=eval_res["uba_risk_score"],
                is_anomalous=eval_res["is_anomalous"],
                anomaly_flags=eval_res["anomaly_flags"],
            )
            created.append(obj)

        return Response(
            {"analyzed": len(created), "results": UserBehaviorRecordSerializer(created, many=True).data},
            status=status.HTTP_201_CREATED,
        )


class SecurityRiskScoreView(APIView):
    permission_classes = [ReadOnlyOrAnalyst]

    def get(self, request):
        history = SecurityRiskSnapshotSerializer(SecurityRiskSnapshot.objects.all()[:20], many=True).data
        current = calculate_security_risk_score(persist=False)
        return Response({"current": current, "history": history})

    def post(self, request):
        snapshot_data = calculate_security_risk_score(persist=True)
        return Response(snapshot_data, status=status.HTTP_201_CREATED)
