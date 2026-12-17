"""API tests for Audit Log endpoints."""
import pytest
from apps.audit.models import AuditLog


@pytest.mark.django_db
class TestAuditAPI:
    def test_lab_admin_can_view_audit_logs(self, auth_client_factory, lab_admin_user, laboratory):
        AuditLog.objects.create(
            actor=lab_admin_user,
            actor_email=lab_admin_user.email,
            laboratory=laboratory,
            action="TEST_ACTION",
            resource_type="Test",
            resource_id="1",
        )
        client = auth_client_factory(lab_admin_user)
        resp = client.get("/api/v1/audit/logs/")
        assert resp.status_code == 200
        assert resp.json()["count"] >= 1
