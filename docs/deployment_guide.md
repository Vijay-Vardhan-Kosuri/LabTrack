# Deployment Guide

1. Provision MySQL 8.0+ and Redis 7+.
2. Configure environment variables from `.env.example` (set `DJANGO_DEBUG=False`, strong `DJANGO_SECRET_KEY`, `REPORT_SIGNING_KEY`, `DJANGO_ALLOWED_HOSTS`, `CORS_ALLOWED_ORIGINS`, and MySQL/Redis/SMTP credentials).
3. Build and launch services with Docker Compose (`docker compose up -d --build`) or run Gunicorn (`deployment/gunicorn.conf.py`) + Celery worker/beat + Nginx (`docker/frontend/nginx.conf`).
4. Run `python manage.py migrate`, `python manage.py collectstatic --no-input`, and `python manage.py seed_rbac`.
