"""Unit tests for AuditLog immutability."""
import pytest
from apps.audit.models import AuditLog


@pytest.mark.django_db
class TestAuditLogImmutability:
    def test_audit_log_cannot_be_updated_or_deleted(self, super_admin_user):
        log = AuditLog.objects.create(
            actor=super_admin_user,
            actor_email=super_admin_user.email,
            action="USER_LOGIN",
            resource_type="User",
            resource_id=str(super_admin_user.id),
        )
        log.action = "TAMPERED"
        with pytest.raises(Exception):
            log.save()
        with pytest.raises(Exception):
            log.delete()
