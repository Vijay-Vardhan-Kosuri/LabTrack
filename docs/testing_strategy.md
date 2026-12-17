# Testing Strategy

LabTrack maintains automated test coverage across all layers:

- **Backend Unit Tests (`backend/tests/unit/`)**: Models, RBAC constants, serializers, reference range checks, Westgard QC rules, utilities, pagination, and management commands.
- **Backend API Tests (`backend/tests/api/`)**: DRF endpoint tests for all 18 modules.
- **Backend Integration Tests (`backend/tests/integration/`)**: Multi-step diagnostic workflows, ReportLab PDF generation, billing/refunds, QC resolution, and inventory consumption.
- **Backend Security Tests (`backend/tests/security/`)**: Unauthenticated denial, RBAC enforcement, multi-lab isolation, patient record isolation, privilege escalation prevention, JWT rotation/blacklisting, account lockout, and technician self-approval prevention.
- **Frontend Unit & Component Tests (`frontend/src/tests/components/`)**: Reusable UI components, formatters, and custom hooks using Vitest + React Testing Library.
- **Frontend Integration Tests (`frontend/src/tests/integration/`)**: Page rendering, form validation, and route protection.
- **End-to-End Tests (`tests/e2e/`)**: Playwright specs covering all 12 acceptance scenarios.
