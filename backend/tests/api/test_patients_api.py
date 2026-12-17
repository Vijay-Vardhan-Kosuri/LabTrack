"""API tests for Patient management endpoints."""
import pytest


@pytest.mark.django_db
class TestPatientsAPI:
    def test_receptionist_can_create_and_list_patients(self, auth_client_factory, receptionist_user, laboratory):
        client = auth_client_factory(receptionist_user)
        payload = {
            "laboratory": str(laboratory.id),
            "first_name": "Kiran",
            "last_name": "Desai",
            "date_of_birth": "1988-08-12",
            "gender": "male",
            "blood_group": "A+",
            "phone": "+91-9876501234",
            "email": "kiran.desai@example.com",
        }
        create_resp = client.post("/api/v1/patients/", payload, format="json")
        assert create_resp.status_code == 201
        list_resp = client.get("/api/v1/patients/?search=Kiran")
        assert list_resp.status_code == 200
        assert list_resp.json()["count"] == 1
