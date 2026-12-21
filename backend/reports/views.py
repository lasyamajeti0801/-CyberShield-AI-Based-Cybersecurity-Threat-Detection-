"""Security report generation and CSV/PDF export views."""
import csv
import io
from datetime import timedelta
from django.http import HttpResponse
from django.utils import timezone
from django.utils.dateparse import parse_datetime
from reportlab.lib.pagesizes import letter
from reportlab.pdfgen import canvas
from rest_framework import status, viewsets
from rest_framework.decorators import action
from rest_framework.response import Response

from alerts.models import AlertSeverity, SecurityAlert
from analytics.services import calculate_security_risk_score
from anomalies.models import AnomalyEvent
from audit.models import AuditCategory
from audit.services import record_audit
from authentication.permissions import ReadOnlyOrAnalyst
from incidents.models import SecurityIncident
from monitoring.models import NetworkTrafficLog
from threats.models import ThreatDetectionEvent
from vulnerabilities.models import Vulnerability
from .models import ReportType, SecurityReport
from .utils import sanitize_csv_cell
from .serializers import SecurityReportSerializer


class SecurityReportViewSet(viewsets.ModelViewSet):
    queryset = SecurityReport.objects.select_related("generated_by").all()
    serializer_class = SecurityReportSerializer
    permission_classes = [ReadOnlyOrAnalyst]
    filterset_fields = ["report_type"]
    search_fields = ["title"]

    @action(detail=False, methods=["post"])
    def generate(self, request):
        report_type = str(request.data.get("report_type", ReportType.DAILY)).upper()
        now = timezone.now()
        if report_type == ReportType.WEEKLY:
            default_start = now - timedelta(days=7)
        elif report_type == ReportType.MONTHLY:
            default_start = now - timedelta(days=30)
        else:
            default_start = now - timedelta(days=1)

        start_raw = request.data.get("period_start")
        end_raw = request.data.get("period_end")
        period_start = parse_datetime(start_raw) if start_raw else default_start
        period_end = parse_datetime(end_raw) if end_raw else now
        if period_start is None or period_end is None:
            return Response({"detail": "Invalid period_start or period_end ISO timestamp."}, status=status.HTTP_400_BAD_REQUEST)

        risk = calculate_security_risk_score(persist=False)
        metrics = {
            "traffic_events": NetworkTrafficLog.objects.filter(
                timestamp__range=(period_start, period_end)
            ).count(),
            "threats_detected": ThreatDetectionEvent.objects.filter(
                prediction="THREAT", created_at__range=(period_start, period_end)
            ).count(),
            "anomalies_detected": AnomalyEvent.objects.filter(
                is_anomaly=True, created_at__range=(period_start, period_end)
            ).count(),
            "alerts_total": SecurityAlert.objects.filter(
                created_at__range=(period_start, period_end)
            ).count(),
            "critical_alerts": SecurityAlert.objects.filter(
                severity=AlertSeverity.CRITICAL, created_at__range=(period_start, period_end)
            ).count(),
            "incidents_total": SecurityIncident.objects.filter(
                created_at__range=(period_start, period_end)
            ).count(),
            "vulnerabilities_total": Vulnerability.objects.count(),
            "network_risk_score": risk["overall_score"],
            "risk_level": risk["risk_level"],
        }

        title = request.data.get("title") or f"CyberShield {report_type.title()} Security Report"
        report = SecurityReport.objects.create(
            title=title,
            report_type=report_type,
            period_start=period_start,
            period_end=period_end,
            summary_metrics=metrics,
            generated_by=request.user,
        )
        record_audit(
            action="security_report_generated",
            category=AuditCategory.REPORT,
            actor=request.user,
            target_type="SecurityReport",
            target_id=str(report.id),
            details={"report_type": report_type, "title": title},
        )
        return Response(SecurityReportSerializer(report).data, status=status.HTTP_201_CREATED)

    @action(detail=True, methods=["get"])
    def export(self, request, pk=None):
        report = self.get_object()
        fmt = str(request.query_params.get("export_format", "csv")).lower()

        if fmt == "pdf":
            buffer = io.BytesIO()
            c = canvas.Canvas(buffer, pagesize=letter)
            c.setFont("Helvetica-Bold", 16)
            c.drawString(50, 750, "CyberShield - Security Operations Report")
            c.setFont("Helvetica", 11)
            c.drawString(50, 725, f"Title: {report.title}")
            c.drawString(50, 707, f"Type: {report.report_type}")
            c.drawString(50, 689, f"Period: {report.period_start.isoformat()} to {report.period_end.isoformat()}")
            c.drawString(50, 665, "Measured Summary Metrics:")
            y = 642
            for k, v in report.summary_metrics.items():
                c.drawString(65, y, f"- {k}: {v}")
                y -= 18
            c.showPage()
            c.save()
            pdf_bytes = buffer.getvalue()
            resp = HttpResponse(pdf_bytes, content_type="application/pdf")
            resp["Content-Disposition"] = f'attachment; filename="cybershield_report_{report.id}.pdf"'
            return resp

        output = io.StringIO()
        writer = csv.writer(output)
        writer.writerow(["Metric", "Value"])
        writer.writerow(["Title", sanitize_csv_cell(report.title)])
        writer.writerow(["Report Type", report.report_type])
        writer.writerow(["Period Start", report.period_start.isoformat()])
        writer.writerow(["Period End", report.period_end.isoformat()])
        for k, v in report.summary_metrics.items():
            writer.writerow([sanitize_csv_cell(k), sanitize_csv_cell(v)])
        resp = HttpResponse(output.getvalue(), content_type="text/csv")
        resp["Content-Disposition"] = f'attachment; filename="cybershield_report_{report.id}.csv"'
        return resp
