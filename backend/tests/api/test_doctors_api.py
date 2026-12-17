"""API tests for Doctors endpoints."""
import pytest


@pytest.mark.django_db
class TestDoctorsAPI:
    def test_receptionist_creates_and_lists_doctors(self, auth_client_factory, receptionist_user, laboratory):
        client = auth_client_factory(receptionist_user)
        resp = client.post(
            "/api/v1/patients/doctors/",
            {
                "laboratory": str(laboratory.id),
                "name": "Sunita Rao",
                "specialization": "Pathology",
                "phone": "+91-9811100022",
            },
            format="json",
        )
        assert resp.status_code == 201
        assert client.get("/api/v1/patients/doctors/").status_code == 200
