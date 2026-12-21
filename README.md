# CyberShield – AI-Based Cybersecurity Threat Detection System

CyberShield is an enterprise-grade, defensive cybersecurity operations platform that analyzes authorized network traffic logs, system authentication events, security indicators, and pre-extracted datasets using machine learning and explainable AI.

## Key Capabilities

- **Authentication & RBAC**: JWT authentication, session management, password reset, account lockout, and 5 enterprise roles (`Super Admin`, `Security Administrator`, `Security Analyst`, `Incident Manager`, `Read-only Viewer`).
- **Security Operations Dashboard**: Real-time posture KPIs, network risk score, severity distribution, detection trends, audit activity, and measured model metrics.
- **Network Traffic & Intrusion Detection**: Authorized CSV/JSON log ingestion, protocol/bandwidth analytics, and supervised classification (`Random Forest`, `Logistic Regression`, `Decision Tree`, `SVM`, `XGBoost`, `TensorFlow ANN`).
- **Anomaly Detection**: `Isolation Forest`, `TensorFlow Autoencoder`, and `Statistical Z-Score/MAD` with configurable thresholds and historical comparison.
- **Safe Offline Phishing & Malware Metadata Analysis**: Lexical/structural offline URL/email scoring (never visits external URLs) and static file metadata classification (never executes binaries).
- **User Behavior Analytics (UBA)**: Failed login spikes, unusual login hours, unexpected device changes, and abnormal IP shifts.
- **Real-Time Alerts & Incident Response**: Django Channels WebSocket alerts (`/ws/alerts/`), acknowledge/resolve lifecycle, incident notes, timelines, and resolution reports.
- **Assets, Vulnerabilities & Threat Intelligence**: Device inventory, CVSS v3 scoring and remediation, and searchable IOC feeds.
- **Explainable AI (SHAP & LIME)**: Feature importance charts, contributing risk factors, confidence scores, and documented model limitations.
- **Reporting, Audit Logging & Settings**: Daily/weekly/monthly/custom CSV and ReportLab PDF exports, redacted audit trails, and centralized RBAC administration.

## Documentation

- [System Architecture](docs/architecture.md)
- [Installation & Environment Setup](docs/installation.md)
- [API Reference](docs/api-reference.md)
- [Machine Learning Pipeline & Evaluation](docs/ml-pipeline.md)
- [User Guide](docs/user-guide.md)
- [Testing & Deployment Guide](docs/testing-and-deployment.md)
- [Dataset Schemas & Licensing](docs/datasets.md)
- [SOC Triage & Incident Playbook](docs/soc-playbook.md)
- [Security Hardening & Threat Model](docs/security-hardening.md)
- [Troubleshooting Guide](docs/troubleshooting.md)
- [Security Policy](SECURITY.md)
- [Contributing Guidelines](CONTRIBUTING.md)
