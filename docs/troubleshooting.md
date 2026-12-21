# CyberShield Troubleshooting & Operations FAQ

## 1. Playwright E2E fails with `Invalid credentials` or empty tables
Ensure migrations and demo seed data have been applied locally:
```bash
cd backend && python manage.py migrate
cd .. && python scripts/seed_data.py
```

## 2. Database contention when running E2E tests in parallel
SQLite serializes concurrent writes. Run Playwright with a single worker locally:
```bash
cd frontend && npx playwright test --workers=1
```
For multi-worker production workloads, set `DB_ENGINE=postgres` in `.env` or use `docker compose up --build`.

## 3. WebSocket alerts show Standby
Ensure the backend is launched with ASGI (`daphne -b 0.0.0.0 -p 8000 cybershield.asgi:application`) or `manage.py runserver` (which serves Channels ASGI in development when `daphne` is in `INSTALLED_APPS`).
