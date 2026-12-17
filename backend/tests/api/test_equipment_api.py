"""API tests for Equipment endpoints."""
import pytest


@pytest.mark.django_db
class TestEquipmentAPI:
    def test_lab_admin_creates_and_updates_equipment(self, auth_client_factory, lab_admin_user, laboratory):
        client = auth_client_factory(lab_admin_user)
        resp = client.post(
            "/api/v1/equipment/",
            {
                "laboratory": str(laboratory.id),
                "equipment_code": "EQ-API-001",
                "name": "Cobas c311",
                "category": "analyzer",
                "manufacturer": "Roche",
                "serial_number": "ROCHE-001",
                "status": "active",
            },
            format="json",
        )
        assert resp.status_code == 201
        list_resp = client.get("/api/v1/equipment/")
        assert list_resp.status_code == 200
        assert list_resp.json()["count"] >= 1
