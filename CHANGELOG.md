# Changelog

All notable changes to CyberShield will be documented in this file.

## [1.1.0] - 2026-12-21

### Added
- Production PostgreSQL initialization script (`infrastructure/postgres/init.sql`) and Redis configuration (`infrastructure/redis/redis.conf`).
- Docker Compose backend HTTP healthcheck and `celery_beat` scheduled task service.
- Full verification runner (`scripts/run_checks.py`) executing Django system/migration checks, 66 backend tests, 17 ML tests, and frontend typecheck/lint/build.
- Extended documentation covering dataset schemas (`docs/datasets.md`), SOC incident playbook (`docs/soc-playbook.md`), security hardening (`docs/security-hardening.md`), and troubleshooting (`docs/troubleshooting.md`).
- Expanded backend, ML, and Playwright E2E test coverage across all modules (`pytest.ini` importlib collection mode and WebSocket transactional DB test fix).

## [1.0.0] - 2026-12-19

### Added
- Full Django 6 + DRF + Channels + Celery backend across 12 apps (`authentication`, `audit`, `monitoring`, `threats`, `anomalies`, `alerts`, `incidents`, `assets`, `vulnerabilities`, `intelligence`, `analytics`, `reports`).
- Machine learning & XAI engine supporting 5 public dataset schemas (`CICIDS2017`, `UNSW-NB15`, `NSL-KDD`, `CIC-DDoS2019`, `TON_IoT`), leak-free preprocessing, 8 ML/DL algorithms, and SHAP + LIME explainability.
- React + TypeScript + Vite + Tailwind CSS enterprise frontend with dark/light mode, Recharts analytics, WebSocket alert notifications, and all 20 functional modules.
- Docker Compose multi-service deployment, Pytest backend/ML suites, Playwright E2E suite, and full documentation.

## [0.1.0] - 2026-12-18

### Added
- Initial repository structure, licensing, security policy, and GitHub collaboration templates.
