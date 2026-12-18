FROM python:3.12-slim

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PYTHONPATH=/app:/app/backend

WORKDIR /app

RUN apt-get update && apt-get install -y --no-install-recommends \
    build-essential \
    libpq-dev \
    && rm -rf /var/lib/apt/lists/*

COPY backend/requirements.txt /app/backend/requirements.txt
COPY machine_learning/requirements.txt /app/machine_learning/requirements.txt

RUN pip install --no-cache-dir --upgrade pip && \
    pip install --no-cache-dir -r /app/backend/requirements.txt && \
    pip install --no-cache-dir -r /app/machine_learning/requirements.txt

COPY backend /app/backend
COPY machine_learning /app/machine_learning
COPY datasets /app/datasets
COPY scripts /app/scripts

WORKDIR /app/backend

RUN mkdir -p /app/backend/staticfiles /app/backend/media && \
    python manage.py collectstatic --noinput || true

EXPOSE 8000

CMD ["sh", "-c", "python manage.py migrate --noinput && daphne -b 0.0.0.0 -p 8000 cybershield.asgi:application"]
