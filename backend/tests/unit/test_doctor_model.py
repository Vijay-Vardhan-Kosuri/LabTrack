"""Unit tests for Doctor model string representation and filtering."""
import pytest
from apps.patients.models import Doctor


@pytest.mark.django_db
class TestDoctorModel:
    def test_doctor_str_and_active_flag(self, laboratory):
        doc = Doctor.objects.create(
            laboratory=laboratory,
            name="Anil Sharma",
            specialization="Cardiology",
            phone="+91-9800011122",
        )
        assert str(doc) == "Dr. Anil Sharma"
        assert doc.is_active is True
