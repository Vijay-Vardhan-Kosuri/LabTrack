"""Unit tests for Invoice status transitions."""
from decimal import Decimal
import pytest
from apps.billing.models import Invoice
from tests.factories import PatientFactory, TestOrderFactory


@pytest.mark.django_db
class TestInvoiceStatusUnit:
    def test_invoice_status_choices(self, laboratory):
        p = PatientFactory(laboratory=laboratory)
        o = TestOrderFactory(laboratory=laboratory, patient=p)
        inv = Invoice.objects.create(
            invoice_number="INV-ST-001",
            laboratory=laboratory,
            patient=p,
            test_order=o,
            total_amount=Decimal("100.00"),
            amount_due=Decimal("100.00"),
            status=Invoice.STATUS_ISSUED,
        )
        assert inv.status == "issued"
