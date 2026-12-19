# CyberShield REST & WebSocket API Reference

Interactive OpenAPI/Swagger documentation is served at `/api/v1/docs/` and schema JSON at `/api/v1/schema/`.

## Authentication (`/api/v1/auth/`)
- `POST /api/v1/auth/register/` — Public self-registration (enforces `VIEWER` role)
- `POST /api/v1/auth/login/` — Obtain JWT `access` and `refresh` tokens + record session
- `POST /api/v1/auth/refresh/` — Rotate refresh token
- `POST /api/v1/auth/logout/` — Blacklist refresh token and revoke session
- `GET, PATCH /api/v1/auth/me/` — Current user profile
- `POST /api/v1/auth/password-reset/` & `/password-reset/confirm/` — Password reset flow
- `GET /api/v1/auth/sessions/` & `POST /api/v1/auth/sessions/<id>/revoke/` — Active session control
- `CRUD /api/v1/auth/users/` — User & RBAC management (`SECURITY_ADMIN` / `SUPER_ADMIN`)

## Monitoring & Datasets (`/api/v1/monitoring/`)
- `GET, POST /api/v1/monitoring/logs/` — Network traffic records
- `POST /api/v1/monitoring/ingest/` — Authorized CSV/JSON log ingestion
- `GET /api/v1/monitoring/analytics/` — Protocol, bandwidth, and time-series statistics
- `GET, POST /api/v1/monitoring/datasets/` — Supported dataset specs & CSV validation upload

## Threats, Models, Phishing, Malware & XAI (`/api/v1/threats/`)
- `GET /api/v1/threats/models/` & `POST /api/v1/threats/models/<id>/activate/`
- `POST /api/v1/threats/models/train/` — Train & evaluate ML models
- `POST /api/v1/threats/detect/` — Run AI intrusion classification
- `GET /api/v1/threats/events/` — Query threat detection events
- `POST /api/v1/threats/explain/` — Generate SHAP and/or LIME attributions
- `POST /api/v1/threats/phishing/analyze/` & `GET /api/v1/threats/phishing/history/`
- `POST /api/v1/threats/malware/classify/` & `GET /api/v1/threats/malware/history/`

## Anomaly Detection (`/api/v1/anomalies/`)
- `POST /api/v1/anomalies/detect/` — Isolation Forest, Autoencoder, or Statistical Z-Score
- `GET /api/v1/anomalies/events/` & `GET /api/v1/anomalies/history/`

## Alerts & Incidents (`/api/v1/alerts/`, `/api/v1/incidents/`)
- `CRUD /api/v1/alerts/`, `POST /api/v1/alerts/<id>/acknowledge/`, `POST /api/v1/alerts/<id>/resolve/`
- WebSocket `ws://<host>/ws/alerts/` — Live alert notifications
- `CRUD /api/v1/incidents/`, `POST /api/v1/incidents/<id>/add_note/`, `POST /api/v1/incidents/<id>/resolve/`

## Assets, Vulnerabilities & Intelligence
- `CRUD /api/v1/assets/`
- `CRUD /api/v1/vulnerabilities/`, `POST /api/v1/vulnerabilities/import_report/`
- `CRUD /api/v1/intelligence/`, `POST /api/v1/intelligence/import_feed/`

## Analytics, Reports & Audit
- `GET /api/v1/analytics/dashboard/` — SOC dashboard KPIs and charts
- `POST /api/v1/analytics/uba/analyze/` & `GET /api/v1/analytics/uba/events/`
- `GET, POST /api/v1/analytics/risk-score/`
- `CRUD /api/v1/reports/`, `POST /api/v1/reports/generate/`, `GET /api/v1/reports/<id>/export/?export_format=csv|pdf`
- `GET /api/v1/audit/logs/` & `GET, PATCH /api/v1/audit/settings/`
