"""Security test ensuring patients can only access their own released reports."""
import pytest
from apps.accounts.constants import Role
from apps.reports.models import DiagnosticReport
from tests.conftest import create_user_with_role
from tests.factories import PatientFactory, TestOrderFactory


@pytest.mark.django_db
class TestPatientReportSecurity:
    def test_patient_cannot_access_other_patient_or_unreleased_report(
        self, auth_client_factory, patient_user, pathologist_user, laboratory
    ):
        self_patient = PatientFactory(laboratory=laboratory, user=patient_user)
        other_user = create_user_with_role("other2@labtrack.test", Role.PATIENT, laboratory)
        other_patient = PatientFactory(laboratory=laboratory, user=other_user)

        order1 = TestOrderFactory(laboratory=laboratory, patient=self_patient)
        draft_report = DiagnosticReport.objects.create(
            report_number="RPT-SEC-DRAFT",
            laboratory=laboratory,
            patient=self_patient,
            test_order=order1,
            status="draft",
            verification_code="VER-SEC-1",
        )
        order2 = TestOrderFactory(laboratory=laboratory, patient=other_patient)
        other_report = DiagnosticReport.objects.create(
            report_number="RPT-SEC-OTHER",
            laboratory=laboratory,
            patient=other_patient,
            test_order=order2,
            status="released",
            approved_by=pathologist_user,
            verification_code="VER-SEC-2",
        )

        client = auth_client_factory(patient_user)
        assert client.get(f"/api/v1/reports/{other_report.id}/").status_code in (403, 404)
        assert client.get(f"/api/v1/reports/{draft_report.id}/download/").status_code in (400, 403, 404)
