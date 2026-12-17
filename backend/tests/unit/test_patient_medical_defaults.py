"""Unit tests for PatientMedicalInformation choices and defaults."""
import datetime
import pytest
from apps.patients.models import Patient, PatientMedicalInformation


@pytest.mark.django_db
class TestPatientMedicalDefaults:
    def test_medical_info_defaults(self, laboratory):
        p = Patient.objects.create(
            patient_id="PAT-MED-01",
            laboratory=laboratory,
            first_name="Kunal",
            last_name="Verma",
            date_of_birth=datetime.date(1991, 4, 10),
            gender="male",
            phone="+91-9812345678",
        )
        m = PatientMedicalInformation.objects.create(patient=p)
        assert m.smoking_status == "never"
        assert m.alcohol_consumption == "none"
