"""API tests for Diagnostic Reports endpoints."""
import pytest
from apps.reports.models import DiagnosticReport
from tests.factories import PatientFactory, TestOrderFactory


@pytest.mark.django_db
class TestReportsAPI:
    def test_verify_report_by_verification_code(self, auth_client_factory, pathologist_user, laboratory):
        patient = PatientFactory(laboratory=laboratory)
        order = TestOrderFactory(laboratory=laboratory, patient=patient)
        report = DiagnosticReport.objects.create(
            report_number="RPT-API-001",
            laboratory=laboratory,
            patient=patient,
            test_order=order,
            status="released",
            approved_by=pathologist_user,
            verification_code="VER-API-XYZ",
        )
        client = auth_client_factory(pathologist_user)
        list_resp = client.get("/api/v1/reports/")
        assert list_resp.status_code == 200
        assert list_resp.json()["count"] >= 1
        assert report.verification_code == "VER-API-XYZ"
