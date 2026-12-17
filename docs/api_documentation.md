# API Documentation

LabTrack exposes a versioned REST API under `/api/v1/` with OpenAPI 3.0 schemas via `drf-spectacular`.

- **Swagger UI**: `/api/docs/`
- **ReDoc**: `/api/redoc/`
- **OpenAPI JSON/YAML**: `/api/schema/`

## Primary Route Groups
- `/api/v1/auth/` — Authentication, JWT refresh/logout, profile, password reset, users, roles, permissions
- `/api/v1/patients/` — Patients, medical info, referring doctors
- `/api/v1/appointments/` — Scheduling, confirmation, check-in, cancellation
- `/api/v1/test-catalog/` — Categories, diagnostic tests, reference ranges, packages, test orders
- `/api/v1/billing/` — Invoices, payments, discounts, refunds, tax configurations
- `/api/v1/samples/` & `/api/v1/sample-tracking/` — Collection, labels, reception, acceptance, rejection, chain-of-custody
- `/api/v1/test-allocation/` — Technician assignment and workload
- `/api/v1/laboratory/` — Laboratories, departments, memberships, settings
- `/api/v1/equipment/` — Equipment, calibration, maintenance
- `/api/v1/inventory/` — Items, batches, suppliers, purchase orders, stock movements
- `/api/v1/quality-control/` — Control materials, Westgard QC runs, rules
- `/api/v1/results/` — Result entry, versioning, pathologist review/approval/rejection
- `/api/v1/reports/` — Report generation, approval, release, PDF download, verification
- `/api/v1/notifications/` — In-app notifications and delivery tracking
- `/api/v1/audit/` — Immutable audit logs
- `/api/v1/analytics/` & `/api/v1/administration/` — Role dashboards and system health
