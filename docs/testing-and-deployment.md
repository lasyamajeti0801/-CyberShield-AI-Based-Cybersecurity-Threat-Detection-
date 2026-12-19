# Testing & Deployment Guide

## Automated Testing

### Backend & Security Tests (Pytest)
```bash
cd backend
pytest
```

### Machine Learning & XAI Tests (Pytest)
```bash
pytest machine_learning/tests
```

### Frontend Typecheck, Lint & Build
```bash
cd frontend
npm run typecheck
npm run lint
npm run build
```

### End-to-End Browser Tests (Playwright)
Ensure `scripts/seed_data.py` has been run, then execute:
```bash
cd frontend
npm run test:e2e
```

## Docker Compose Deployment

1. Copy `.env.example` to `.env` and set production credentials (`DJANGO_SECRET_KEY`, `POSTGRES_PASSWORD`, `DJANGO_DEBUG=False`).
2. Launch all services:
   ```bash
   docker compose up --build -d
   ```
   Services started: `postgres`, `redis`, `backend` (Daphne ASGI), `celery_worker`, `frontend`, and `nginx` on port `80`.

## CI/CD Workflow Template

A ready-to-use GitHub Actions CI definition is located at `infrastructure/ci/ci.yml`. To activate automated runs on GitHub, copy it to `.github/workflows/ci.yml` using a token with `workflow` OAuth scope (`gh auth refresh -h github.com -s workflow`).
