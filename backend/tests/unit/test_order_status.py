"""Unit tests for TestOrder status and priority choices."""
import pytest
from apps.test_catalog.models import TestOrder
from tests.factories import PatientFactory


@pytest.mark.django_db
class TestOrderStatusUnit:
    def test_order_priority_and_status(self, laboratory):
        p = PatientFactory(laboratory=laboratory)
        order = TestOrder.objects.create(
            order_id="ORD-UNIT-901",
            laboratory=laboratory,
            patient=p,
            priority="stat",
            status="pending",
        )
        assert order.priority == "stat"
        assert order.status == "pending"
