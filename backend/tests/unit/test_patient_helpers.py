"""Unit tests for Patient age and identifier formatting."""
import datetime
import pytest
from tests.factories import PatientFactory


@pytest.mark.django_db
class TestPatientHelpers:
    def test_patient_str_and_age_calculation(self, laboratory):
        p = PatientFactory(
            laboratory=laboratory,
            first_name="Meera",
            last_name="Nair",
            date_of_birth=datetime.date(2000, 1, 1),
        )
        assert "Meera Nair" in str(p)
        assert p.age >= 25
