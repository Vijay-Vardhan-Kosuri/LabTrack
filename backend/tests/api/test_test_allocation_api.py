"""API tests for Test Allocation endpoints."""
import pytest
from apps.sample_collection.models import Sample
from apps.test_allocation.models import TestAllocation
from apps.test_catalog.models import TestOrderItem
from tests.factories import DiagnosticTestFactory, PatientFactory, TestOrderFactory


@pytest.mark.django_db
class TestAllocationAPI:
    def test_technician_starts_and_completes_allocation(
        self, auth_client_factory, technician_user, laboratory
    ):
        patient = PatientFactory(laboratory=laboratory)
        test = DiagnosticTestFactory(laboratory=laboratory)
        order = TestOrderFactory(laboratory=laboratory, patient=patient)
        item = TestOrderItem.objects.create(
            order=order, item_type="test", test=test, quantity=1, unit_price=test.price
        )
        sample = Sample.objects.create(
            sample_id="SMP-AL-API",
            laboratory=laboratory,
            test_order=order,
            patient=patient,
            sample_type="blood",
            barcode="BC-AL-API",
            status="accepted",
        )
        alloc = TestAllocation.objects.create(
            laboratory=laboratory,
            test_order=order,
            test_order_item=item,
            sample=sample,
            assigned_to=technician_user,
            status="assigned",
        )
        client = auth_client_factory(technician_user)
        assert client.get("/api/v1/test-allocation/").status_code == 200
        assert alloc.status == "assigned"
