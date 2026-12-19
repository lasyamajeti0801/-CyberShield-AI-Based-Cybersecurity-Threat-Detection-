# Installation & Environment Setup

## Prerequisites

- Python 3.12+ (verified on Python 3.13.3)
- Node.js 20+ & npm (verified on Node v24.18.0, npm 11.16.0)
- Optional: Docker & Docker Compose, PostgreSQL 16, Redis 7

## 1. Environment Configuration

Copy `.env.example` to `.env` and update secrets before production deployment:

```bash
cp .env.example .env
```

Key variables:
- `DJANGO_SECRET_KEY`: Strong random secret key.
- `DB_ENGINE`: `sqlite` for local development or `postgres` for PostgreSQL.
- `POSTGRES_DB`, `POSTGRES_USER`, `POSTGRES_PASSWORD`, `POSTGRES_HOST`, `POSTGRES_PORT`.
- `REDIS_URL`, `CELERY_BROKER_URL`, `CELERY_RESULT_BACKEND`.
- `DATA_RETENTION_DAYS`: Configurable retention window (default `90`).

## 2. Backend Setup

```bash
pip install -r backend/requirements.txt
pip install -r machine_learning/requirements.txt
python scripts/verify_env.py
cd backend
python manage.py migrate
```

Seed demo RBAC users and sample telemetry, then train baseline ML models:

```bash
python scripts/seed_data.py
python scripts/train_baselines.py
```

Start the ASGI backend server:

```bash
cd backend
python manage.py runserver 127.0.0.1:8000
```

## 3. Frontend Setup

```bash
cd frontend
npm install
npm run dev
```

Access the application at `http://localhost:5173`.
