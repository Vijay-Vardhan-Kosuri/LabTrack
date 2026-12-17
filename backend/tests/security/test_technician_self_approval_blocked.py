"""Security test ensuring technicians cannot self-approve their own results."""
import pytest
from apps.results.models import TestResult
from apps.sample_collection.models import Sample
from apps.test_catalog.models import TestOrderItem
from tests.factories import DiagnosticTestFactory, PatientFactory, TestOrderFactory


@pytest.mark.django_db
class TestTechnicianSelfApprovalBlocked:
    def test_technician_cannot_approve_own_submitted_result(
        self, auth_client_factory, technician_user, laboratory
    ):
        patient = PatientFactory(laboratory=laboratory)
        test = DiagnosticTestFactory(laboratory=laboratory)
        order = TestOrderFactory(laboratory=laboratory, patient=patient)
        item = TestOrderItem.objects.create(
            order=order, item_type="test", test=test, quantity=1, unit_price=test.price
        )
        sample = Sample.objects.create(
            sample_id="SMP-SELF-01",
            laboratory=laboratory,
            test_order=order,
            patient=patient,
            sample_type="blood",
            barcode="BC-SELF-01",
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
            result_value="10.5",
        )
        client = auth_client_factory(technician_user)
        resp = client.post(f"/api/v1/results/{result.id}/approve/", {}, format="json")
        assert resp.status_code == 403
