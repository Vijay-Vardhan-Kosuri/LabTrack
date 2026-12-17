"""Security tests for multi-laboratory data isolation."""
import pytest
from tests.factories import PatientFactory


@pytest.mark.django_db
class TestMultiLabIsolation:
    def test_staff_only_sees_own_laboratory_patients(
        self, auth_client_factory, receptionist_user, laboratory, second_laboratory
    ):
        own_patient = PatientFactory(laboratory=laboratory, first_name="LabOne")
        other_patient = PatientFactory(laboratory=second_laboratory, first_name="LabTwo")

        client = auth_client_factory(receptionist_user)
        resp = client.get("/api/v1/patients/")
        assert resp.status_code == 200
        ids = {item["id"] for item in resp.json()["results"]}
        assert str(own_patient.id) in ids
        assert str(other_patient.id) not in ids

        detail_resp = client.get(f"/api/v1/patients/{other_patient.id}/")
        assert detail_resp.status_code == 404
