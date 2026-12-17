"""API tests for Test Results endpoints."""
import pytest
from apps.results.models import TestResult
from apps.sample_collection.models import Sample
from apps.test_catalog.models import TestOrderItem
from tests.factories import DiagnosticTestFactory, PatientFactory, TestOrderFactory


@pytest.mark.django_db
class TestResultsAPI:
    def test_pathologist_can_reject_submitted_result(
        self, auth_client_factory, technician_user, pathologist_user, laboratory
    ):
        patient = PatientFactory(laboratory=laboratory)
        test = DiagnosticTestFactory(laboratory=laboratory)
        order = TestOrderFactory(laboratory=laboratory, patient=patient)
        item = TestOrderItem.objects.create(
            order=order, item_type="test", test=test, quantity=1, unit_price=test.price
        )
        sample = Sample.objects.create(
            sample_id="SMP-RES-API",
            laboratory=laboratory,
            test_order=order,
            patient=patient,
            sample_type="blood",
            barcode="BC-RES-API",
            status="accepted",
        )
        result = TestResult.objects.create(
            laboratory=laboratory,
            test_order=order,
            test_order_item=item,
            test=test,
            sample=sample,
            performed_by=technician_user,
            status="submitted",
            result_value="999",
        )
        path_client = auth_client_factory(pathologist_user)
        rej_resp = path_client.post(
            f"/api/v1/results/{result.id}/reject/",
            {"rejection_reason": "Possible dilution error", "comments": "Repeat test"},
            format="json",
        )
        assert rej_resp.status_code == 200
        result.refresh_from_db()
        assert result.status == "in_progress"
