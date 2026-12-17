"""Unit tests for Appointment model."""
import datetime
import pytest
from apps.appointments.models import Appointment
from tests.factories import PatientFactory


@pytest.mark.django_db
class TestAppointmentModel:
    def test_create_appointment(self, laboratory):
        patient = PatientFactory(laboratory=laboratory)
        apt = Appointment.objects.create(
            appointment_number="APT-UNIT-001",
            laboratory=laboratory,
            patient=patient,
            appointment_type="scheduled",
            status="scheduled",
            scheduled_date=datetime.date.today() + datetime.timedelta(days=1),
            scheduled_time=datetime.time(10, 30),
        )
        assert apt.status == "scheduled"
        assert apt.appointment_number == "APT-UNIT-001"
