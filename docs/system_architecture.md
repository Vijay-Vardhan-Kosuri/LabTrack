# System Architecture

LabTrack follows a **modular monolithic** architecture with a decoupled React/TypeScript SPA frontend and a Django REST Framework backend.

## Architectural Layers

```mermaid
flowchart LR
    UI["React + TypeScript SPA (Vite / Tailwind)"] -->|HTTPS / JWT| API["Django REST Framework API"]
    UI -->|WebSocket| WS["Django Channels (ASGI)"]
    API --> AUTH["Accounts & RBAC Middleware"]
    API --> MODULES["18 Domain Apps (Patients, Samples, Results, Reports, Billing, Inventory, QC, Audit...)"]
    MODULES --> MYSQL[("MySQL 8.0+ Primary DB")]
    MODULES --> REDIS[("Redis Cache / Broker")]
    REDIS --> CELERY["Celery Workers (PDF Reports, Email/SMS Notifications)"]
```

## Design Principles
1. **Strict Backend Authorization**: Every API view enforces role- and laboratory-scoped permissions independently of the frontend UI.
2. **Laboratory Data Isolation**: Non-super-admin staff are scoped to their active `LaboratoryMembership` records; patients are scoped strictly to their own `Patient` profile.
3. **Immutable Audit & Chain-of-Custody**: `AuditLog` and `SampleTrackingEvent` enforce append-only persistence at the model layer.
4. **Asynchronous Heavy Workloads**: PDF report rendering (WeasyPrint / ReportLab) and notification dispatch run via Celery + Redis.
