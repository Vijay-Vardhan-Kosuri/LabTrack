"""Security test for administration endpoints access control."""
import pytest


@pytest.mark.django_db
class TestAdministrationSecurity:
    def test_non_admin_cannot_access_administration_endpoints(
        self, auth_client_factory, receptionist_user, patient_user
    ):
        for u in (receptionist_user, patient_user):
            client = auth_client_factory(u)
            resp = client.get("/api/v1/administration/system-health/")
            assert resp.status_code in (403, 404)
