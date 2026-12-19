# CyberShield User Guide

## Signing In & Navigation

1. Open CyberShield (`http://localhost:5173`) and sign in with your enterprise credentials.
2. Use the top header toggle to switch between **Dark Mode** (navy/black + cyan/purple) and **Light Mode**.
3. Monitor the live WebSocket indicator in the header for real-time alert notifications.

## Key Workflows

- **SOC Dashboard (`/`)**: Review monitored events, detected threats, critical alerts, active/resolved incidents, network risk score, trends, and ML metrics.
- **Network Traffic (`/traffic`)**: Upload authorized `.csv` or `.json` network logs and analyze protocol/bandwidth distributions.
- **Intrusion Detection (`/intrusion`)**: Classify flow records using the active or selected model and click **Explain** to inspect attributions in Explainable AI.
- **Anomaly Detection (`/anomalies`)**: Choose Isolation Forest, TensorFlow Autoencoder, or Statistical Z-Score/MAD and tune the anomaly threshold slider.
- **Offline Phishing & Malware (`/phishing`, `/malware`)**: Evaluate suspicious URLs/emails offline or classify file metadata safely without executing files.
- **User Behavior Analytics (`/uba`)**: Score login events for failed-attempt spikes, unusual hours, device changes, and IP shifts.
- **Alerts & Incidents (`/alerts`, `/incidents`)**: Acknowledge/resolve alerts and manage incident investigations with notes, timelines, and resolution reports.
- **Assets, Vulnerabilities & Threat Intel (`/assets`, `/vulnerabilities`, `/threat-intel`)**: Track organizational devices, CVSS findings, and IOCs.
- **Models, Reports, Audit, Settings & Admin**: Upload datasets, train models, export CSV/PDF reports, inspect audit logs, tune policies, and administer users.
