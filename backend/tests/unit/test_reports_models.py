"""Unit tests for ReportApproval and DiagnosticReport models."""
import pytest
from apps.reports.models import DiagnosticReport, ReportApproval
from tests.factories import PatientFactory, TestOrderFactory


@pytest.mark.django_db
class TestReportModels:
    def test_report_and_approval_record(self, laboratory, pathologist_user):
        patient = PatientFactory(laboratory=laboratory)
        order = TestOrderFactory(laboratory=laboratory, patient=patient)
        report = DiagnosticReport.objects.create(
            report_number="RPT-UNIT-001",
            laboratory=laboratory,
            patient=patient,
            test_order=order,
            status="approved",
            approved_by=pathologist_user,
            verification_code="VER-UNIT-123",
        )
        approval = ReportApproval.objects.create(
            report=report,
            performed_by=pathologist_user,
            action="approved",
            comments="Verified",
        )
        assert report.verification_code == "VER-UNIT-123"
        assert approval.performed_by == pathologist_user
