# CyberShield – AI-Based Cybersecurity Threat Detection System

CyberShield is an enterprise-grade, defensive cybersecurity operations platform that analyzes authorized network traffic logs, system authentication events, security indicators, and pre-extracted datasets using machine learning and explainable AI.

## Key Capabilities

- **Authentication & RBAC**: JWT authentication, session management, and 5 enterprise roles (`Super Admin`, `Security Administrator`, `Security Analyst`, `Incident Manager`, `Read-only Viewer`).
- **Security Operations Dashboard**: Real-time posture metrics, network risk score, severity breakdowns, detection trends, and model performance tracking.
- **Network Traffic & Intrusion Detection**: Authorized CSV/JSON log ingestion, protocol analytics, and supervised classification for DoS, brute-force, botnet, and anomalous traffic indicators.
- **Anomaly Detection**: Isolation Forest, TensorFlow Autoencoder, and statistical Z-score/IQR detectors with configurable thresholds.
- **Phishing & Malware Risk Classification**: Offline URL/email feature extraction and safe metadata-based risk classification (no execution or automatic external URL fetching).
- **User Behavior Analytics (UBA)**: Detection of failed login spikes, unusual login hours, and unexpected device/IP shifts.
- **Alerts, Incidents, Vulnerabilities, Assets & Threat Intel**: Full SOC workflow with WebSocket real-time alerts, incident timelines, CVSS tracking, asset inventory, and indicator feeds.
- **Explainable AI (SHAP & LIME)**: Feature attributions, confidence scores, contributing risk factors, and documented model limitations.
- **Reporting & Audit Logging**: Daily/weekly/monthly/custom PDF and CSV exports alongside tamper-evident audit logs.

## Repository Structure

```text
CyberShield/
├── frontend/          # React + TypeScript + Vite + Tailwind CSS UI
├── backend/           # Django + DRF + Channels + Celery API
├── machine_learning/  # Preprocessing, training, evaluation, inference, XAI
├── datasets/          # Public dataset schemas & synthetic sample generators
├── scripts/           # Seed, bootstrap, and verification utilities
├── docs/              # Architecture, API, ML, testing, deployment docs
├── infrastructure/    # Nginx, Postgres, Redis, monitoring configs
└── docker-compose.yml
```

## Quick Start

See [docs/installation.md](docs/installation.md) and [docs/deployment.md](docs/deployment.md) once initialized.
