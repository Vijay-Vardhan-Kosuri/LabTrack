"""Integration test for ReportLab PDF generation and verification code."""
import os
import pytest
from apps.reports.models import DiagnosticReport, ReportResult
from apps.reports.tasks import generate_pdf_report_task
from apps.results.models import TestResult
from apps.sample_collection.models import Sample
from tests.factories import DiagnosticTestFactory, PatientFactory, TestOrderFactory
from apps.test_catalog.models import TestOrderItem


@pytest.mark.django_db
class TestReportPDFGeneration:
    def test_generate_pdf_report_task_creates_valid_pdf(
        self, laboratory, technician_user, pathologist_user, tmp_path, settings
    ):
        settings.MEDIA_ROOT = str(tmp_path)
        patient = PatientFactory(laboratory=laboratory)
        test = DiagnosticTestFactory(laboratory=laboratory, name="Hemoglobin", code="HB-PDF")
        order = TestOrderFactory(laboratory=laboratory, patient=patient)
        order_item = TestOrderItem.objects.create(
            order=order, item_type="test", test=test, quantity=1, unit_price=test.price
        )
        sample = Sample.objects.create(
            sample_id="SMP-PDF-001",
            laboratory=laboratory,
            test_order=order,
            patient=patient,
            sample_type="blood",
            barcode="BC-PDF-001",
            status="accepted",
        )
        result = TestResult.objects.create(
            laboratory=laboratory,
            test_order=order,
            test_order_item=order_item,
            test=test,
            sample=sample,
            performed_by=technician_user,
            status="approved",
            result_value="14.2",
            unit="g/dL",
            reference_range_display="12.0 - 16.0 g/dL",
            approved_by=pathologist_user,
        )
        report = DiagnosticReport.objects.create(
            report_number="RPT-PDF-001",
            laboratory=laboratory,
            patient=patient,
            test_order=order,
            status="approved",
            approved_by=pathologist_user,
            verification_code="VER-PDF-999",
        )
        ReportResult.objects.create(report=report, result=result, display_order=1)

        res = generate_pdf_report_task(str(report.id))
        assert res["status"] == "success"
        pdf_full_path = os.path.join(str(tmp_path), res["file"])
        assert os.path.exists(pdf_full_path)
        with open(pdf_full_path, "rb") as fh:
            header = fh.read(5)
        assert header == b"%PDF-"
