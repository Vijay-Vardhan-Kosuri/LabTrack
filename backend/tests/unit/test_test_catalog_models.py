"""Unit tests for TestCatalog, ReferenceRange, and TestOrder models."""
from decimal import Decimal
import pytest
from tests.factories import DiagnosticTestFactory, LaboratoryFactory, PatientFactory, ReferenceRangeFactory, TestOrderFactory
from apps.test_catalog.models import TestOrderItem


@pytest.mark.django_db
class TestCatalogModels:
    def test_reference_range_association(self):
        test = DiagnosticTestFactory(code="GLU-FAST", name="Fasting Glucose", price=Decimal("250.00"))
        rr = ReferenceRangeFactory(test=test, normal_min=Decimal("70.00"), normal_max=Decimal("99.00"))
        assert test.reference_ranges.count() == 1
        assert rr.normal_min == Decimal("70.00")

    def test_test_order_item_line_total(self):
        lab = LaboratoryFactory()
        patient = PatientFactory(laboratory=lab)
        order = TestOrderFactory(laboratory=lab, patient=patient)
        test = DiagnosticTestFactory(laboratory=lab, price=Decimal("400.00"))
        item = TestOrderItem.objects.create(
            order=order,
            item_type="test",
            test=test,
            quantity=2,
            unit_price=Decimal("400.00"),
            discount=Decimal("50.00"),
        )
        assert item.line_total == Decimal("750.00")
