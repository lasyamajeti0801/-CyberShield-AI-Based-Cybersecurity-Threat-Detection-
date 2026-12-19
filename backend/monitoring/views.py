"""Views for network traffic monitoring, CSV/JSON log ingestion, analytics, and datasets."""
import io
import json
from pathlib import Path
import pandas as pd
from django.conf import settings
from django.db.models import Count, Sum
from django.db.models.functions import TruncHour
from rest_framework import status, viewsets
from rest_framework.parsers import FormParser, JSONParser, MultiPartParser
from rest_framework.response import Response
from rest_framework.views import APIView

from audit.models import AuditCategory
from audit.services import record_audit
from authentication.permissions import ReadOnlyOrAnalyst
from machine_learning.preprocessing.datasets import (
    DATASET_SPECS,
    generate_synthetic_network_dataset,
    map_to_canonical_columns,
    validate_dataset_schema,
)
from .models import DatasetRecord, NetworkTrafficLog, TrafficStatus
from .serializers import DatasetRecordSerializer, NetworkTrafficLogSerializer


def _infer_row_status(label_val: str, failed_logins: int, syn_count: int) -> tuple[str, str]:
    lbl = str(label_val or "NORMAL").strip().upper()
    if lbl not in ("", "0", "NORMAL", "BENIGN", "SAFE"):
        return TrafficStatus.MALICIOUS, lbl
    if failed_logins >= 5 or syn_count >= 100:
        return TrafficStatus.SUSPICIOUS, "SUSPICIOUS_ACTIVITY"
    return TrafficStatus.NORMAL, "NORMAL"


class NetworkTrafficLogViewSet(viewsets.ModelViewSet):
    queryset = NetworkTrafficLog.objects.all()
    serializer_class = NetworkTrafficLogSerializer
    permission_classes = [ReadOnlyOrAnalyst]
    filterset_fields = ["protocol", "status", "threat_category", "dataset_source"]
    search_fields = ["source_ip", "destination_ip", "threat_category", "protocol"]
    ordering_fields = ["timestamp", "src_bytes", "dst_bytes", "packet_count", "confidence_score"]


class TrafficIngestView(APIView):
    """Ingest authorized network logs via CSV file upload or JSON records array."""

    permission_classes = [ReadOnlyOrAnalyst]
    parser_classes = [MultiPartParser, FormParser, JSONParser]

    def post(self, request):
        records = []
        source_name = request.data.get("dataset_source", "AUTHORIZED_INGEST")

        uploaded_file = request.FILES.get("file")
        if uploaded_file is not None:
            fname = uploaded_file.name.lower()
            if not (fname.endswith(".csv") or fname.endswith(".json")):
                return Response(
                    {"detail": "Only .csv and .json log files are allowed."},
                    status=status.HTTP_400_BAD_REQUEST,
                )
            content = uploaded_file.read().decode("utf-8", errors="replace")
            if fname.endswith(".csv"):
                df = pd.read_csv(io.StringIO(content)).head(2000)
                records = df.to_dict(orient="records")
            else:
                parsed = json.loads(content)
                records = parsed if isinstance(parsed, list) else parsed.get("records", [])
        else:
            raw_records = request.data.get("records")
            if isinstance(raw_records, list):
                records = raw_records[:2000]
            elif isinstance(request.data, dict) and "source_ip" in request.data:
                records = [request.data]

        if not records:
            return Response(
                {"detail": "No valid traffic records provided."},
                status=status.HTTP_400_BAD_REQUEST,
            )

        created_objs = []
        for idx, rec in enumerate(records):
            failed = int(float(rec.get("failed_logins", 0) or 0))
            syn = int(float(rec.get("syn_flag_count", rec.get("SYN Flag Count", 0)) or 0))
            stat, cat = _infer_row_status(rec.get("label", rec.get("Label", "NORMAL")), failed, syn)
            created_objs.append(
                NetworkTrafficLog(
                    source_ip=str(rec.get("source_ip", rec.get("src_ip", f"10.0.1.{(idx % 240) + 2}"))),
                    destination_ip=str(rec.get("destination_ip", rec.get("dst_ip", "172.16.0.10"))),
                    source_port=int(float(rec.get("source_port", 49152 + (idx % 1000)) or 0)),
                    destination_port=int(float(rec.get("destination_port", rec.get("dst_port", rec.get("Destination Port", 443))) or 80)),
                    protocol=str(rec.get("protocol", rec.get("protocol_type", "TCP"))).upper()[:24],
                    duration=float(rec.get("duration", rec.get("Flow Duration", 0.5)) or 0.0),
                    src_bytes=int(float(rec.get("src_bytes", 0) or 0)),
                    dst_bytes=int(float(rec.get("dst_bytes", 0) or 0)),
                    packet_count=int(float(rec.get("packet_count", 1) or 1)),
                    failed_logins=failed,
                    syn_flag_count=syn,
                    ack_flag_count=int(float(rec.get("ack_flag_count", 0) or 0)),
                    status=stat,
                    threat_category=cat,
                    confidence_score=0.92 if stat != TrafficStatus.NORMAL else 0.96,
                    dataset_source=str(source_name)[:64],
                    ingested_by=request.user,
                )
            )

        NetworkTrafficLog.objects.bulk_create(created_objs)
        record_audit(
            action="network_traffic_ingested",
            category=AuditCategory.ADMIN,
            actor=request.user,
            target_type="NetworkTrafficLog",
            target_id=str(len(created_objs)),
            ip_address=request.META.get("REMOTE_ADDR"),
            details={"ingested_count": len(created_objs), "source": source_name},
        )
        return Response(
            {"ingested": len(created_objs), "dataset_source": source_name},
            status=status.HTTP_201_CREATED,
        )


class TrafficAnalyticsView(APIView):
    """Return traffic statistics, protocol classification, bandwidth analytics, and trend series."""

    permission_classes = [ReadOnlyOrAnalyst]

    def get(self, request):
        qs = NetworkTrafficLog.objects.all()
        agg = qs.aggregate(
            total_events=Count("id"),
            total_src_bytes=Sum("src_bytes"),
            total_dst_bytes=Sum("dst_bytes"),
            total_packets=Sum("packet_count"),
        )
        by_protocol = list(
            qs.values("protocol")
            .annotate(count=Count("id"), bytes=Sum("src_bytes") + Sum("dst_bytes"))
            .order_by("-count")[:10]
        )
        by_status = list(qs.values("status").annotate(count=Count("id")).order_by("-count"))
        by_source_ip = list(
            qs.values("source_ip")
            .annotate(count=Count("id"), total_bytes=Sum("src_bytes") + Sum("dst_bytes"))
            .order_by("-count")[:8]
        )
        hourly = list(
            qs.annotate(bucket=TruncHour("timestamp"))
            .values("bucket")
            .annotate(
                total=Count("id"),
                bytes=Sum("src_bytes") + Sum("dst_bytes"),
            )
            .order_by("bucket")[:24]
        )
        return Response(
            {
                "summary": {
                    "total_events": agg["total_events"] or 0,
                    "total_src_bytes": agg["total_src_bytes"] or 0,
                    "total_dst_bytes": agg["total_dst_bytes"] or 0,
                    "total_bandwidth_bytes": (agg["total_src_bytes"] or 0) + (agg["total_dst_bytes"] or 0),
                    "total_packets": agg["total_packets"] or 0,
                },
                "protocol_distribution": by_protocol,
                "status_distribution": by_status,
                "top_sources": by_source_ip,
                "historical_trend": [
                    {
                        "timestamp": h["bucket"].isoformat() if h["bucket"] else "",
                        "events": h["total"],
                        "bytes": h["bytes"] or 0,
                    }
                    for h in hourly
                ],
            }
        )


class DatasetRecordViewSet(viewsets.ReadOnlyModelViewSet):
    queryset = DatasetRecord.objects.all()
    serializer_class = DatasetRecordSerializer
    permission_classes = [ReadOnlyOrAnalyst]


class DatasetUploadView(APIView):
    """Upload and validate public/custom CSV cybersecurity datasets."""

    permission_classes = [ReadOnlyOrAnalyst]
    parser_classes = [MultiPartParser, FormParser, JSONParser]

    def get(self, request):
        specs = [
            {
                "name": s.name,
                "description": s.description,
                "license_note": s.license_note,
                "expected_columns": list(s.expected_columns),
            }
            for s in DATASET_SPECS.values()
        ]
        return Response({"supported_datasets": specs})

    def post(self, request):
        dataset_type = request.data.get("dataset_type", "CUSTOM")
        dataset_name = request.data.get("name", f"Dataset-{dataset_type}")
        uploaded = request.FILES.get("file")

        if uploaded is None and request.data.get("generate_synthetic"):
            n_rows = min(int(request.data.get("rows", 500)), 5000)
            df = generate_synthetic_network_dataset(n_samples=n_rows, seed=42)
            file_name = f"synthetic_{n_rows}.csv"
        elif uploaded is not None:
            if not uploaded.name.lower().endswith(".csv"):
                return Response(
                    {"detail": "Only CSV files are supported for dataset training uploads."},
                    status=status.HTTP_400_BAD_REQUEST,
                )
            file_name = Path(uploaded.name).name
            content = uploaded.read().decode("utf-8", errors="replace")
            df = pd.read_csv(io.StringIO(content))
        else:
            return Response(
                {"detail": "Provide a CSV file or set generate_synthetic=true."},
                status=status.HTTP_400_BAD_REQUEST,
            )

        report = validate_dataset_schema(
            df, dataset_name=dataset_type if dataset_type in DATASET_SPECS else None
        )
        upload_dir = Path(settings.CYBERSHIELD_DATASETS_DIR) / "uploaded"
        upload_dir.mkdir(parents=True, exist_ok=True)
        safe_path = upload_dir / f"{pd.Timestamp.now('UTC').strftime('%Y%m%d%H%M%S')}_{file_name}"

        if report["valid"]:
            canonical_df = map_to_canonical_columns(
                df, dataset_name=dataset_type if dataset_type in DATASET_SPECS else None
            )
            canonical_df.to_csv(safe_path, index=False)

        rec = DatasetRecord.objects.create(
            name=dataset_name,
            dataset_type=report.get("detected_schema") or dataset_type,
            file_name=file_name,
            file_path=str(safe_path) if report["valid"] else "",
            row_count=int(report.get("row_count", len(df))),
            column_count=int(report.get("column_count", len(df.columns))),
            is_valid=bool(report["valid"]),
            validation_report=report,
            uploaded_by=request.user,
        )
        record_audit(
            action="dataset_uploaded",
            category=AuditCategory.MODEL,
            actor=request.user,
            target_type="DatasetRecord",
            target_id=str(rec.id),
            details={"name": rec.name, "valid": rec.is_valid, "rows": rec.row_count},
        )
        http_code = status.HTTP_201_CREATED if rec.is_valid else status.HTTP_400_BAD_REQUEST
        return Response(DatasetRecordSerializer(rec).data, status=http_code)
