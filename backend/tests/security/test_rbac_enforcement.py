"""Security tests for RBAC enforcement across roles."""
import pytest


@pytest.mark.django_db
class TestRBACEnforcement:
    def test_unauthenticated_requests_denied(self, api_client):
        for endpoint in ["/api/v1/patients/", "/api/v1/billing/invoices/", "/api/v1/audit/logs/"]:
            resp = api_client.get(endpoint)
            assert resp.status_code == 401

    def test_patient_cannot_access_staff_endpoints(self, auth_client_factory, patient_user):
        client = auth_client_factory(patient_user)
        assert client.get("/api/v1/audit/logs/").status_code == 403
        assert client.get("/api/v1/auth/users/").status_code == 403
        assert client.get("/api/v1/auth/roles/").status_code == 403

    def test_technician_cannot_approve_results(self, auth_client_factory, technician_user):
        client = auth_client_factory(technician_user)
        resp = client.post("/api/v1/results/00000000-0000-0000-0000-000000000000/approve/", {}, format="json")
        assert resp.status_code in (403, 404)
