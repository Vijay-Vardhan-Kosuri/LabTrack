"""Unit tests for TestAllocation model."""
import pytest
from apps.sample_collection.models import Sample
from apps.test_allocation.models import TestAllocation
from apps.test_catalog.models import TestOrderItem
from tests.factories import DiagnosticTestFactory, PatientFactory, TestOrderFactory


@pytest.mark.django_db
class TestAllocationModel:
    def test_create_test_allocation(self, laboratory, technician_user):
        patient = PatientFactory(laboratory=laboratory)
        test = DiagnosticTestFactory(laboratory=laboratory)
        order = TestOrderFactory(laboratory=laboratory, patient=patient)
        order_item = TestOrderItem.objects.create(
            order=order, item_type="test", test=test, quantity=1, unit_price=test.price
        )
        sample = Sample.objects.create(
            sample_id="SMP-ALC-001",
            laboratory=laboratory,
            test_order=order,
            patient=patient,
            sample_type="blood",
            barcode="BC-ALC-001",
            status="accepted",
        )
        alloc = TestAllocation.objects.create(
            laboratory=laboratory,
            test_order=order,
            test_order_item=order_item,
            sample=sample,
            assigned_to=technician_user,
            status="assigned",
            priority="routine",
        )
        assert alloc.assigned_to == technician_user
        assert alloc.status == "assigned"
