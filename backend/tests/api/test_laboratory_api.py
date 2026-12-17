"""API tests for Laboratory and Department endpoints."""
import pytest


@pytest.mark.django_db
class TestLaboratoryAPI:
    def test_super_admin_lists_and_creates_laboratory(self, auth_client_factory, super_admin_user):
        client = auth_client_factory(super_admin_user)
        resp = client.post(
            "/api/v1/laboratory/",
            {
                "name": "Metro Diagnostics",
                "code": "LAB-METRO",
                "email": "metro@labtrack.test",
                "phone": "+91-9800001111",
                "address_line1": "10 MG Road",
                "city": "Pune",
                "state": "Maharashtra",
                "pincode": "411001",
            },
            format="json",
        )
        assert resp.status_code == 201
        assert client.get("/api/v1/laboratory/").status_code == 200
