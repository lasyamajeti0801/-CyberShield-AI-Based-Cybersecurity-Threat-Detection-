"""Celery tasks for automated security report generation."""
from datetime import timedelta
from celery import shared_task
from django.utils import timezone
from alerts.models import AlertSeverity, SecurityAlert
from analytics.services import calculate_security_risk_score
from anomalies.models import AnomalyEvent
from incidents.models import SecurityIncident
from monitoring.models import NetworkTrafficLog
from threats.models import ThreatDetectionEvent
from vulnerabilities.models import Vulnerability
from .models import ReportType, SecurityReport


@shared_task(name="reports.generate_scheduled_report")
def generate_scheduled_report_task(report_type: str = ReportType.DAILY, title: str | None = None) -> str:
    """Generate a scheduled Daily/Weekly/Monthly SecurityReport and return its UUID."""
    rtype = str(report_type).upper()
    now = timezone.now()
    days = 30 if rtype == ReportType.MONTHLY else (7 if rtype == ReportType.WEEKLY else 1)
    start = now - timedelta(days=days)
    risk = calculate_security_risk_score(persist=False)

    metrics = {
        "traffic_events": NetworkTrafficLog.objects.filter(timestamp__range=(start, now)).count(),
        "threats_detected": ThreatDetectionEvent.objects.filter(
            prediction="THREAT", created_at__range=(start, now)
        ).count(),
        "anomalies_detected": AnomalyEvent.objects.filter(
            is_anomaly=True, created_at__range=(start, now)
        ).count(),
        "alerts_total": SecurityAlert.objects.filter(created_at__range=(start, now)).count(),
        "critical_alerts": SecurityAlert.objects.filter(
            severity=AlertSeverity.CRITICAL, created_at__range=(start, now)
        ).count(),
        "incidents_total": SecurityIncident.objects.filter(created_at__range=(start, now)).count(),
        "vulnerabilities_total": Vulnerability.objects.count(),
        "network_risk_score": risk["overall_score"],
        "risk_level": risk["risk_level"],
    }
    report = SecurityReport.objects.create(
        title=title or f"Scheduled {rtype.title()} CyberShield Report",
        report_type=rtype,
        period_start=start,
        period_end=now,
        summary_metrics=metrics,
    )
    return str(report.id)
