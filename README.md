# LabTrack – Diagnostic Laboratory Management System

LabTrack is a full-stack, role-based diagnostic laboratory management system designed to manage the complete laboratory lifecycle: patient registration, appointments, diagnostic test catalog and ordering, billing and payments, sample collection and chain-of-custody tracking, test allocation, technician result entry, pathologist review and electronic approval, signed PDF report generation with QR verification, notifications, inventory, equipment, quality control, analytics, and immutable audit logging.

## Technology Stack

- **Frontend**: React 18, TypeScript, Vite, Tailwind CSS, React Router v6, Axios, TanStack Query, React Hook Form, Zod, Lucide React, Recharts
- **Backend**: Python, Django, Django REST Framework, Simple JWT, Django Filter, Celery, Redis, Django Channels, drf-spectacular (OpenAPI/Swagger), ReportLab / WeasyPrint
- **Database**: MySQL 8.0+ (with `utf8mb4` encoding, foreign-key constraints, indexing, and atomic transactions)
- **Testing**: Pytest, pytest-django, Factory Boy, Vitest, React Testing Library, Playwright
- **DevOps & CI/CD**: Docker, Docker Compose, GitHub Actions (`backend-ci.yml`, `frontend-ci.yml`, `integration-tests.yml`, `security-checks.yml`, `code-quality.yml`)

## Repository Structure

```
LabTrack/
├── backend/            # Django REST API, Celery tasks, Channels, and backend tests
├── frontend/           # React + TypeScript + Vite SPA and Vitest tests
├── tests/e2e/          # Playwright end-to-end test suite
├── docs/               # Architecture, DB schema (Mermaid ER), RBAC, workflow, and security docs
├── docker/             # Dockerfiles and MySQL/Nginx configs
├── scripts/            # Setup and test-runner scripts
├── deployment/         # Production Gunicorn and environment templates
└── .github/workflows/  # CI/CD pipelines
```

## Quick Start (Docker Compose)

1. Copy `.env.example` to `.env` and configure your secrets and database credentials:
   ```bash
   cp .env.example .env
   ```
2. Start MySQL, Redis, Django backend, Celery worker/beat, and Nginx frontend:
   ```bash
   docker compose up --build -d
   ```
3. Seed RBAC roles/permissions and optional demo data:
   ```bash
   docker compose exec backend python manage.py seed_rbac
   docker compose exec backend python manage.py seed_demo_data
   ```

## Local Development Setup

### Backend
```bash
cd backend
pip install -r requirements/development.txt
python manage.py migrate
python manage.py seed_rbac
python manage.py seed_demo_data
python manage.py runserver
```

API documentation is available at:
- Swagger UI: `http://localhost:8000/api/docs/`
- ReDoc: `http://localhost:8000/api/redoc/`
- OpenAPI Schema: `http://localhost:8000/api/schema/`

### Frontend
```bash
cd frontend
npm install
npm run dev
```

## Running Tests

### Backend (Pytest)
```bash
cd backend
pytest tests/ --cov=apps
```

### Frontend (Vitest)
```bash
cd frontend
npm test
```

### End-to-End (Playwright)
```bash
npx playwright test
```

## Documentation

See the `docs/` directory for detailed guides:
- [System Architecture](docs/system_architecture.md)
- [Database Schema & ER Diagram](docs/database_schema.md)
- [RBAC & Permissions](docs/rbac_documentation.md)
- [Authentication Flow](docs/authentication_flow.md)
- [Sample Lifecycle](docs/sample_lifecycle.md)
- [Laboratory Workflow](docs/laboratory_workflow.md)
- [API Documentation](docs/api_documentation.md)
- [Testing Strategy](docs/testing_strategy.md)
- [Security Documentation](docs/security_documentation.md)
- [Deployment Guide](docs/deployment_guide.md)
- [Contribution Guidelines](docs/contribution_guidelines.md)
- [Development Progress](docs/development_progress.md)
