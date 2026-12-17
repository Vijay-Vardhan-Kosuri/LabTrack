"""Integration test for the complete diagnostic workflow from registration to report release."""
import pytest
from apps.reports.models import DiagnosticReport, ReportResult
from apps.results.models import TestResult
from apps.sample_collection.models import Sample
from apps.test_catalog.models import TestOrderItem
from tests.factories import DiagnosticTestFactory, PatientFactory, TestOrderFactory


@pytest.mark.django_db
class TestFullDiagnosticWorkflow:
    def test_order_to_sample_to_result_to_report_release(
        self,
        auth_client_factory,
        phlebotomist_user,
        technician_user,
        pathologist_user,
        laboratory,
    ):
        patient = PatientFactory(laboratory=laboratory)
        test = DiagnosticTestFactory(laboratory=laboratory, name="Blood Glucose", code="GLU-E2E")
        order = TestOrderFactory(laboratory=laboratory, patient=patient, status="confirmed")
        order_item = TestOrderItem.objects.create(
            order=order, item_type="test", test=test, quantity=1, unit_price=test.price
        )
        sample = Sample.objects.create(
            sample_id="SMP-E2E-001",
            laboratory=laboratory,
            test_order=order,
            patient=patient,
            sample_type="serum",
            barcode="BC-E2E-001",
            status="collection_requested",
        )

        # 1. Phlebotomist collects sample
        phleb = auth_client_factory(phlebotomist_user)
        assert phleb.post(f"/api/v1/samples/{sample.id}/collect/", {}, format="json").status_code == 200

        # 2. Technician receives, accepts, enters result, and submits
        tech = auth_client_factory(technician_user)
        assert tech.post(f"/api/v1/samples/{sample.id}/receive/", {}, format="json").status_code == 200
        assert tech.post(f"/api/v1/samples/{sample.id}/accept/", {}, format="json").status_code == 200

        result = TestResult.objects.create(
            laboratory=laboratory,
            test_order=order,
            test_order_item=order_item,
            test=test,
            sample=sample,
            status="pending",
        )
        enter_resp = tech.post(
            f"/api/v1/results/{result.id}/enter_result/",
            {"result_value": "94.5", "technician_remarks": "Fasting specimen"},
            format="json",
        )
        assert enter_resp.status_code == 200
        assert tech.post(f"/api/v1/results/{result.id}/submit_for_review/", {}, format="json").status_code == 200

        # 3. Pathologist approves result
        path = auth_client_factory(pathologist_user)
        assert path.post(
            f"/api/v1/results/{result.id}/approve/",
            {"comments": "Normal fasting glucose"},
            format="json",
        ).status_code == 200

        # 4. Report created, approved, and released
        report = DiagnosticReport.objects.create(
            report_number="RPT-E2E-001",
            laboratory=laboratory,
            patient=patient,
            test_order=order,
            status="approved",
            approved_by=pathologist_user,
            verification_code="VER-E2E-001",
        )
        ReportResult.objects.create(report=report, result=result, display_order=1)
        rel_resp = path.post(f"/api/v1/reports/{report.id}/release/", {}, format="json")
        assert rel_resp.status_code == 200
        report.refresh_from_db()
        assert report.status == "released"
