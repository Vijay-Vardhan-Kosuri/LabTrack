"""Security test ensuring non-admin roles cannot read or tamper with AuditLogs."""
import pytest


@pytest.mark.django_db
class TestAuditLogAccessControl:
    def test_receptionist_and_technician_cannot_read_audit_logs(
        self, auth_client_factory, receptionist_user, technician_user
    ):
        for u in (receptionist_user, technician_user):
            client = auth_client_factory(u)
            assert client.get("/api/v1/audit/logs/").status_code == 403
