"""Celery background tasks for asynchronous network traffic log ingestion."""
from typing import Any, Dict, List
from celery import shared_task
from .models import NetworkTrafficLog, TrafficStatus


def ingest_traffic_records(
    records: List[Dict[str, Any]],
    dataset_source: str = "CELERY_ASYNC",
    user=None,
) -> int:
    """Persist normalized network flow records and return inserted count."""
    created_objs = []
    for idx, rec in enumerate(records[:5000]):
        failed = int(float(rec.get("failed_logins", 0) or 0))
        syn = int(float(rec.get("syn_flag_count", rec.get("SYN Flag Count", 0)) or 0))
        lbl = str(rec.get("label", rec.get("Label", "NORMAL")) or "NORMAL").strip().upper()
        if lbl not in ("", "0", "NORMAL", "BENIGN", "SAFE"):
            stat, cat = TrafficStatus.MALICIOUS, lbl
        elif failed >= 5 or syn >= 100:
            stat, cat = TrafficStatus.SUSPICIOUS, "SUSPICIOUS_ACTIVITY"
        else:
            stat, cat = TrafficStatus.NORMAL, "NORMAL"

        created_objs.append(
            NetworkTrafficLog(
                source_ip=str(rec.get("source_ip", rec.get("src_ip", f"10.0.1.{(idx % 240) + 2}"))),
                destination_ip=str(rec.get("destination_ip", rec.get("dst_ip", "172.16.0.10"))),
                source_port=int(float(rec.get("source_port", 49152 + (idx % 1000)) or 0)),
                destination_port=int(float(rec.get("destination_port", rec.get("dst_port", 443)) or 80)),
                protocol=str(rec.get("protocol", rec.get("protocol_type", "TCP"))).upper()[:24],
                duration=float(rec.get("duration", 0.5) or 0.0),
                src_bytes=int(float(rec.get("src_bytes", 0) or 0)),
                dst_bytes=int(float(rec.get("dst_bytes", 0) or 0)),
                packet_count=int(float(rec.get("packet_count", 1) or 1)),
                failed_logins=failed,
                syn_flag_count=syn,
                ack_flag_count=int(float(rec.get("ack_flag_count", 0) or 0)),
                status=stat,
                threat_category=cat,
                confidence_score=0.92 if stat != TrafficStatus.NORMAL else 0.96,
                dataset_source=str(dataset_source)[:64],
                ingested_by=user if getattr(user, "is_authenticated", False) else None,
            )
        )
    NetworkTrafficLog.objects.bulk_create(created_objs)
    return len(created_objs)


@shared_task(name="monitoring.ingest_traffic_batch")
def ingest_traffic_batch_task(records: List[Dict[str, Any]], dataset_source: str = "CELERY_ASYNC") -> int:
    """Celery task wrapper for asynchronous traffic batch ingestion."""
    return ingest_traffic_records(records, dataset_source=dataset_source)
