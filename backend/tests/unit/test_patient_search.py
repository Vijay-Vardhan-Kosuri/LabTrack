"""Unit tests for Patient duplicate detection and search."""
import datetime
import pytest
from apps.patients.models import Patient


@pytest.mark.django_db
class TestPatientSearch:
    def test_filter_patients_by_phone_and_name(self, laboratory):
        Patient.objects.create(
            patient_id="PAT-SRCH-01",
            laboratory=laboratory,
            first_name="Siddharth",
            last_name="Malhotra",
            date_of_birth=datetime.date(1985, 1, 1),
            gender="male",
            phone="+91-9111222333",
        )
        assert Patient.objects.filter(phone="+91-9111222333").count() == 1
        assert Patient.objects.filter(first_name__icontains="sidd").count() == 1
