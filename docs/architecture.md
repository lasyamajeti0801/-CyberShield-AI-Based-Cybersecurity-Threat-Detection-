# CyberShield System Architecture

## 1. Project Introduction & Problem Statement

Modern enterprise networks generate high-volume telemetry across firewalls, endpoints, authentication directories, and cloud workloads. Security Operations Centers (SOCs) struggle with alert fatigue, opaque black-box ML alerts, fragmented incident workflows, and manual compliance reporting.

**CyberShield** is a defensive, AI-powered cybersecurity threat detection and SOC operations platform built to analyze authorized network traffic logs, authentication events, file metadata, and threat indicators while providing transparent SHAP/LIME explanations and structured incident response.

## 2. High-Level Architecture

```text
+-------------------------------------------------------------------+
|                     React + TypeScript + Vite                     |
|   Tailwind CSS | Framer Motion | Recharts | Lucide | Axios JWT    |
+------------------------+------------------------+-----------------+
                         | HTTPS / REST           | WebSockets (/ws/alerts/)
+------------------------v------------------------v-----------------+
|                    Nginx Reverse Proxy (:80)                      |
+------------------------+------------------------------------------+
                         |
+------------------------v------------------------------------------+
|          Django 6 + DRF + Channels (Daphne ASGI :8000)            |
|  authentication | monitoring | threats | anomalies | alerts       |
|  incidents | assets | vulnerabilities | intelligence | analytics  |
|  reports | audit                                                  |
+-------------+------------------------+----------------------------+
              |                        |
+-------------v----------+  +----------v----------------------------+
| PostgreSQL 16 / SQLite |  | Redis 7 + Celery Worker               |
+------------------------+  +----------+----------------------------+
                                       |
                            +----------v----------------------------+
                            | machine_learning/                     |
                            | preprocessing | training | evaluation |
                            | inference | explainability (SHAP/LIME)|
                            +---------------------------------------+
```

## 3. Role-Based Access Control (RBAC)

| Role | Code | Permissions |
|---|---|---|
| Super Admin | `SUPER_ADMIN` | Full platform, user, role, settings, and SOC operations access |
| Security Administrator | `SECURITY_ADMIN` | User/role administration, system configuration, and all SOC operations |
| Security Analyst | `SECURITY_ANALYST` | Traffic ingestion, AI detection, XAI, alerts, assets, vulns, IOCs, reports |
| Incident Manager | `INCIDENT_MANAGER` | Incident lifecycle, assignment, notes, timelines, resolution reports |
| Read-only Viewer | `VIEWER` | Read-only access to dashboards, alerts, incidents, reports, and metrics |
