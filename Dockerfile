# ─────────────────────────────────────────────────────────────
# Stage 1 – Build dependencies in a lightweight Python base
# ─────────────────────────────────────────────────────────────
FROM python:3.11-slim AS builder

# System packages needed to compile cryptography & pymysql wheels
RUN apt-get update && apt-get install -y --no-install-recommends \
        build-essential \
        pkg-config \
        default-libmysqlclient-dev \
    && rm -rf /var/lib/apt/lists/*

WORKDIR /build
COPY requirements.txt .
RUN pip install --upgrade pip && \
    pip install --no-cache-dir --prefix=/install -r requirements.txt

# ─────────────────────────────────────────────────────────────
# Stage 2 – Lean runtime image
# ─────────────────────────────────────────────────────────────
FROM python:3.11-slim AS runtime

# Security: run as non-root user
RUN useradd --create-home appuser

# Copy installed packages from builder stage
COPY --from=builder /install /usr/local

# App setup
WORKDIR /app
COPY --chown=appuser:appuser . .

# Create reports folder (static asset storage)
RUN mkdir -p /app/app/static/reports && chown -R appuser:appuser /app

USER appuser

# Environment defaults (can be overridden by docker-compose / k8s)
ENV FLASK_APP=run.py \
    FLASK_ENV=production \
    DB_TYPE=sqlite \
    PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1

EXPOSE 5000

# Gunicorn production server (install it inside the container)
RUN pip install --no-cache-dir gunicorn==22.0.0

# Entrypoint: seed DB then start gunicorn
CMD ["sh", "-c", "python run.py --setup-only 2>/dev/null; gunicorn --bind 0.0.0.0:5000 --workers 2 --timeout 120 run:app"]
