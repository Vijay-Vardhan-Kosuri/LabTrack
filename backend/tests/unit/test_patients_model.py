"""Unit tests for Patient model and demographics."""
import datetime
import pytest
from apps.patients.models import Patient, PatientMedicalInformation


@pytest.mark.django_db
class TestPatientModel:
    def test_patient_creation_and_age(self, laboratory):
        dob = datetime.date.today() - datetime.timedelta(days=365 * 30 + 10)
        patient = Patient.objects.create(
            patient_id="PAT-UNIT-001",
            laboratory=laboratory,
            first_name="Aarav",
            last_name="Mehta",
            date_of_birth=dob,
            gender="male",
            blood_group="B+",
            phone="+91-9876543211",
        )
        assert patient.full_name == "Aarav Mehta"
        assert patient.age >= 29
        assert patient.is_active is True

    def test_patient_medical_info_one_to_one(self, laboratory):
        patient = Patient.objects.create(
            patient_id="PAT-UNIT-002",
            laboratory=laboratory,
            first_name="Neha",
            last_name="Gupta",
            date_of_birth=datetime.date(1995, 3, 20),
            gender="female",
            blood_group="unknown",
            phone="+91-9876543212",
        )
        med = PatientMedicalInformation.objects.create(
            patient=patient,
            allergies="Penicillin",
            chronic_conditions="Hypothyroidism",
        )
        assert patient.medical_info == med
        assert "Penicillin" in med.allergies
