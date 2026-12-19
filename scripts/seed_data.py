"""Idempotent local development & evaluation seed script for CyberShield."""
import os
import sys
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
BACKEND_DIR = REPO_ROOT / "backend"
sys.path.insert(0, str(REPO_ROOT))
sys.path.insert(0, str(BACKEND_DIR))
os.environ.setdefault("DJANGO_SETTINGS_MODULE", "cybershield.settings")

import django  # noqa: E402

django.setup()

from django.conf import settings  # noqa: E402
from alerts.models import AlertSeverity, AlertStatus, SecurityAlert  # noqa: E402
from analytics.models import UserBehaviorRecord  # noqa: E402
from analytics.services import calculate_security_risk_score  # noqa: E402
from anomalies.models import AnomalyEvent  # noqa: E402
from assets.models import Asset, AssetStatus, AssetType, RiskLevel  # noqa: E402
from audit.models import AuditCategory, SystemConfiguration  # noqa: E402
from audit.services import record_audit  # noqa: E402
from authentication.models import User, UserRole  # noqa: E402
from incidents.models import IncidentPriority, IncidentStatus, IncidentTimelineEvent, SecurityIncident  # noqa: E402
from intelligence.models import IndicatorType, ThreatIndicator  # noqa: E402
from monitoring.models import NetworkTrafficLog, TrafficStatus  # noqa: E402
from threats.models import MLModelVersion, ThreatDetectionEvent  # noqa: E402
from vulnerabilities.models import RemediationStatus, Vulnerability  # noqa: E402
from machine_learning.inference.registry import save_model_artifact  # noqa: E402
from machine_learning.preprocessing.datasets import generate_synthetic_network_dataset  # noqa: E402
from machine_learning.preprocessing.pipeline import prepare_train_test_data  # noqa: E402
from machine_learning.training.anomaly import train_and_evaluate_anomaly_models  # noqa: E402
from machine_learning.training.supervised import train_and_evaluate_supervised  # noqa: E402


def seed_users() -> User:
    dev_pw = os.environ.get("CYBERSHIELD_DEMO_PASSWORD", "CyberShield!Dev2026")
    accounts = [
        ("superadmin", "superadmin@cybershield.local", UserRole.SUPER_ADMIN, "Security Leadership"),
        ("secadmin", "secadmin@cybershield.local", UserRole.SECURITY_ADMIN, "Security Engineering"),
        ("analyst", "analyst@cybershield.local", UserRole.SECURITY_ANALYST, "SOC Tier-2"),
        ("incidentmgr", "incidentmgr@cybershield.local", UserRole.INCIDENT_MANAGER, "Incident Response"),
        ("viewer", "viewer@cybershield.local", UserRole.VIEWER, "Compliance Audit"),
    ]
    admin_user = None
    for uname, email, role, dept in accounts:
        user, created = User.objects.get_or_create(
            username=uname,
            defaults={
                "email": email,
                "role": role,
                "department": dept,
                "is_staff": role in (UserRole.SUPER_ADMIN, UserRole.SECURITY_ADMIN),
                "is_superuser": role == UserRole.SUPER_ADMIN,
            },
        )
        if created:
            user.set_password(dev_pw)
            user.save()
        if uname == "secadmin":
            admin_user = user
    return admin_user


def seed_models_and_metrics(admin_user: User) -> list[dict]:
    if MLModelVersion.objects.exists():
        return []
    df = generate_synthetic_network_dataset(n_samples=600, seed=42)
    split = prepare_train_test_data(df, test_size=0.25, random_state=42)
    sup = train_and_evaluate_supervised(split)
    anom = train_and_evaluate_anomaly_models(split)

    measured_summary = []
    best_id = None
    best_f1 = -1.0

    for algo, bundle in sup.items():
        m = bundle["metrics"]
        manifest = save_model_artifact(
            name=f"cybershield_{algo}",
            version="v1",
            algorithm=algo,
            model=bundle["model"],
            scaler=split.scaler,
            metrics=m,
            dataset_name="SYNTHETIC_BENCHMARK_600",
            models_dir=settings.CYBERSHIELD_MODELS_DIR,
            background_sample=split.X_train[:60],
        )
        obj = MLModelVersion.objects.create(
            name=manifest["name"],
            version="v1",
            algorithm=algo,
            task_type="INTRUSION",
            dataset_name="SYNTHETIC_BENCHMARK_600",
            artifact_path=manifest["artifact_path"],
            accuracy=m["accuracy"],
            precision=m["precision"],
            recall=m["recall"],
            f1_score=m["f1_score"],
            roc_auc=m["roc_auc"],
            false_positive_rate=m["false_positive_rate"],
            inference_latency_ms=m["inference_latency_ms"],
            confusion_matrix=m["confusion_matrix"],
            is_active=False,
            trained_by=admin_user,
        )
        if m["f1_score"] > best_f1:
            best_f1 = m["f1_score"]
            best_id = obj.id
        measured_summary.append({"algorithm": algo, "task": "INTRUSION", **m})

    if best_id:
        MLModelVersion.objects.filter(id=best_id).update(is_active=True)

    for algo, bundle in anom.items():
        m = bundle["metrics"]
        manifest = save_model_artifact(
            name=f"cybershield_{algo}",
            version="v1",
            algorithm=algo,
            model=bundle["model"],
            scaler=split.scaler,
            metrics=m,
            dataset_name="SYNTHETIC_BENCHMARK_600",
            models_dir=settings.CYBERSHIELD_MODELS_DIR,
            background_sample=split.X_train[:60],
        )
        MLModelVersion.objects.create(
            name=manifest["name"],
            version="v1",
            algorithm=algo,
            task_type="ANOMALY",
            dataset_name="SYNTHETIC_BENCHMARK_600",
            artifact_path=manifest["artifact_path"],
            accuracy=m["accuracy"],
            precision=m["precision"],
            recall=m["recall"],
            f1_score=m["f1_score"],
            roc_auc=m["roc_auc"],
            false_positive_rate=m["false_positive_rate"],
            inference_latency_ms=m["inference_latency_ms"],
            confusion_matrix=m["confusion_matrix"],
            is_active=True,
            trained_by=admin_user,
        )
        measured_summary.append({"algorithm": algo, "task": "ANOMALY", **m})

    return measured_summary


def seed_soc_entities(admin_user: User) -> None:
    SystemConfiguration.get_solo()

    if not Asset.objects.exists():
        fw = Asset.objects.create(
            device_name="fw-edge-01",
            ip_address="10.0.0.1",
            asset_type=AssetType.NETWORK_DEVICE,
            operating_system="Hardened Linux 6.6",
            owner="NetSec Team",
            criticality=RiskLevel.CRITICAL,
            status=AssetStatus.ACTIVE,
            security_risk_level=RiskLevel.MEDIUM,
            risk_score=42.0,
        )
        app = Asset.objects.create(
            device_name="app-prod-01",
            ip_address="10.10.1.25",
            asset_type=AssetType.SERVER,
            operating_system="Ubuntu 24.04 LTS",
            owner="Platform Ops",
            criticality=RiskLevel.HIGH,
            status=AssetStatus.ACTIVE,
            security_risk_level=RiskLevel.HIGH,
            risk_score=64.0,
        )
        Vulnerability.objects.create(
            cve_id="CVE-2026-1042",
            title="TLS Library Buffer Overread",
            category="CRYPTOGRAPHY",
            cvss_score=8.6,
            affected_asset=app,
            remediation_recommendation="Upgrade OpenSSL package to patched release.",
            remediation_status=RemediationStatus.IN_PROGRESS,
        )
        Vulnerability.objects.create(
            cve_id="CVE-2025-4418",
            title="Unrestricted Administrative SNMP Read Access",
            category="MISCONFIGURATION",
            cvss_score=5.4,
            affected_asset=fw,
            remediation_recommendation="Restrict SNMPv3 ACL to management bastion subnet.",
            remediation_status=RemediationStatus.OPEN,
        )

    if not ThreatIndicator.objects.exists():
        ThreatIndicator.objects.create(
            indicator_type=IndicatorType.IP,
            value="198.51.100.77",
            category="BRUTE_FORCE_SOURCE",
            severity="HIGH",
            confidence=0.93,
            source_feed="Enterprise-SOC-Watchlist",
            description="Repeated unauthorized SSH login attempts observed in lab telemetry.",
        )
        ThreatIndicator.objects.create(
            indicator_type=IndicatorType.DOMAIN,
            value="c2-beacon.example.invalid",
            category="BOTNET_C2",
            severity="CRITICAL",
            confidence=0.97,
            source_feed="Trusted-MISP-Feed",
            description="Synthetic sinkholed command-and-control indicator.",
        )

    if not NetworkTrafficLog.objects.exists():
        sample_df = generate_synthetic_network_dataset(n_samples=40, seed=101)
        logs = []
        for idx, row in sample_df.iterrows():
            lbl = str(row["label"])
            stat = TrafficStatus.NORMAL if lbl == "NORMAL" else TrafficStatus.MALICIOUS
            logs.append(
                NetworkTrafficLog(
                    source_ip=f"10.0.{idx % 4}.{(idx * 7) % 240 + 5}",
                    destination_ip="172.16.0.10",
                    source_port=40000 + idx,
                    destination_port=int(row["dst_port"]),
                    protocol=str(row["protocol_type"]),
                    duration=float(row["duration"]),
                    src_bytes=int(row["src_bytes"]),
                    dst_bytes=int(row["dst_bytes"]),
                    packet_count=int(row["packet_count"]),
                    failed_logins=int(row["failed_logins"]),
                    syn_flag_count=int(row["syn_flag_count"]),
                    ack_flag_count=int(row["ack_flag_count"]),
                    status=stat,
                    threat_category=lbl,
                    confidence_score=0.94,
                    dataset_source="SYNTHETIC_SEED",
                    ingested_by=admin_user,
                )
            )
        NetworkTrafficLog.objects.bulk_create(logs)

    if not ThreatDetectionEvent.objects.exists():
        model = MLModelVersion.objects.filter(task_type="INTRUSION", is_active=True).first()
        ThreatDetectionEvent.objects.create(
            source_ip="10.0.2.88",
            destination_ip="172.16.0.10",
            protocol="TCP",
            prediction="THREAT",
            threat_category="DOS_INDICATOR",
            confidence=0.96,
            risk_probability=0.96,
            model_used=model,
            features={"src_bytes": 64000, "packet_count": 980, "syn_flag_count": 420},
            detected_by=admin_user,
        )
        ThreatDetectionEvent.objects.create(
            source_ip="10.0.1.12",
            destination_ip="172.16.0.10",
            protocol="HTTPS",
            prediction="NORMAL",
            threat_category="NORMAL",
            confidence=0.98,
            risk_probability=0.02,
            model_used=model,
            features={"src_bytes": 1200, "packet_count": 16, "syn_flag_count": 1},
            detected_by=admin_user,
        )

    if not AnomalyEvent.objects.exists():
        AnomalyEvent.objects.create(
            source_ip="10.0.2.88",
            detector_type="isolation_forest",
            anomaly_score=0.89,
            threshold_used=0.72,
            is_anomaly=True,
            severity="HIGH",
            summary="High SYN flood rate and abnormal packet volume.",
            detected_by=admin_user,
        )

    if not UserBehaviorRecord.objects.exists():
        UserBehaviorRecord.objects.create(
            username="jdoe",
            source_ip="198.51.100.77",
            device_fingerprint="Unknown-CLI-Client",
            location="Remote-Unverified",
            login_hour=2,
            failed_attempts=6,
            uba_risk_score=0.82,
            is_anomalous=True,
            anomaly_flags=["FAILED_LOGIN_SPIKE", "UNUSUAL_LOGIN_HOUR"],
        )

    if not SecurityAlert.objects.exists():
        SecurityAlert.objects.create(
            title="High-Volume SYN Flood Indicator Detected",
            description="Edge sensor flagged abnormal SYN packet burst targeting 172.16.0.10.",
            category="DOS_INDICATOR",
            severity=AlertSeverity.CRITICAL,
            status=AlertStatus.OPEN,
            source_ip="10.0.2.88",
            target_asset="fw-edge-01",
            confidence_score=0.96,
        )

    if not SecurityIncident.objects.exists():
        inc = SecurityIncident.objects.create(
            title="Automated Brute-Force Spike Against SSH Bastion",
            description="Correlated UBA failed login spike with threat intel watchlist IP 198.51.100.77.",
            priority=IncidentPriority.P1_CRITICAL,
            status=IncidentStatus.INVESTIGATING,
            category="BRUTE_FORCE",
            affected_asset="app-prod-01",
            assigned_to=admin_user,
            created_by=admin_user,
        )
        IncidentTimelineEvent.objects.create(
            incident=inc,
            actor=admin_user,
            event_type="CREATED",
            description="Incident seeded and assigned for SOC triage.",
        )

    calculate_security_risk_score(persist=True)
    record_audit(
        action="database_seeded",
        category=AuditCategory.ADMIN,
        actor=admin_user,
        target_type="CyberShield",
        details={"status": "seeded"},
    )


def main() -> None:
    admin_user = seed_users()
    metrics = seed_models_and_metrics(admin_user)
    seed_soc_entities(admin_user)
    print("CyberShield database seeded successfully.")
    for item in metrics:
        print(
            f"  [{item['task']}] {item['algorithm']}: "
            f"Acc={item['accuracy']:.4f} Prec={item['precision']:.4f} "
            f"Rec={item['recall']:.4f} F1={item['f1_score']:.4f} "
            f"ROC-AUC={item['roc_auc']} FPR={item['false_positive_rate']:.4f} "
            f"Latency={item['inference_latency_ms']:.4f}ms"
        )


if __name__ == "__main__":
    main()
