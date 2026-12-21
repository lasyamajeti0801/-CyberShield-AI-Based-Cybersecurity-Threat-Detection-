"""Celery task for periodic SecurityRiskSnapshot recording."""
from celery import shared_task
from .services import calculate_security_risk_score


@shared_task(name="analytics.snapshot_risk_score")
def snapshot_risk_score_task() -> dict:
    """Persist a point-in-time enterprise security risk snapshot."""
    return calculate_security_risk_score(persist=True)
