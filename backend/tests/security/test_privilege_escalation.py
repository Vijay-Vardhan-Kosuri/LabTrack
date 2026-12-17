"""Security tests preventing patient cross-access and privilege escalation."""
import pytest
from apps.accounts.constants import Role
from apps.patients.models import Patient
from tests.conftest import create_user_with_role
from tests.factories import PatientFactory


@pytest.mark.django_db
class TestPatientAndPrivilegeSecurity:
    def test_patient_cannot_view_other_patient_profile(self, auth_client_factory, patient_user, laboratory):
        PatientFactory(laboratory=laboratory, user=patient_user, first_name="Self")
        other_user = create_user_with_role("otherpatient@labtrack.test", Role.PATIENT, laboratory)
        other_patient = PatientFactory(laboratory=laboratory, user=other_user, first_name="Other")

        client = auth_client_factory(patient_user)
        resp = client.get(f"/api/v1/patients/{other_patient.id}/")
        assert resp.status_code in (403, 404)

    def test_non_super_admin_cannot_create_roles_or_users(self, auth_client_factory, receptionist_user):
        client = auth_client_factory(receptionist_user)
        resp = client.post(
            "/api/v1/auth/users/",
            {
                "email": "escalate@labtrack.test",
                "first_name": "Esc",
                "last_name": "Alate",
                "password": "TestPassword@123!",
            },
            format="json",
        )
        assert resp.status_code == 403
