"""API tests for Appointments endpoints."""
import datetime
import pytest
from tests.factories import PatientFactory


@pytest.mark.django_db
class TestAppointmentsAPI:
    def test_create_confirm_checkin_appointment(self, auth_client_factory, receptionist_user, laboratory):
        client = auth_client_factory(receptionist_user)
        patient = PatientFactory(laboratory=laboratory)
        create_resp = client.post(
            "/api/v1/appointments/",
            {
                "laboratory": str(laboratory.id),
                "patient": str(patient.id),
                "appointment_type": "scheduled",
                "scheduled_date": str(datetime.date.today() + datetime.timedelta(days=2)),
                "scheduled_time": "11:00:00",
            },
            format="json",
        )
        assert create_resp.status_code == 201
        body = create_resp.json()
        apt_id = body.get("data", body)["id"]

        conf_resp = client.post(f"/api/v1/appointments/{apt_id}/confirm/", {}, format="json")
        assert conf_resp.status_code == 200
        conf_body = conf_resp.json()
        assert conf_body.get("data", conf_body)["status"] == "confirmed"
