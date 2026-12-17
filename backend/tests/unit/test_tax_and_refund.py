"""Unit tests for TaxConfiguration and Refund models."""
import datetime
from decimal import Decimal
import pytest
from apps.billing.models import Invoice, Payment, Refund, TaxConfiguration
from tests.factories import PatientFactory, TestOrderFactory


@pytest.mark.django_db
class TestTaxAndRefundModels:
    def test_tax_config_and_refund(self, laboratory, accountant_user):
        tax = TaxConfiguration.objects.create(
            laboratory=laboratory,
            name="GST",
            rate=Decimal("18.00"),
            effective_from=datetime.date.today(),
        )
        assert tax.rate == Decimal("18.00")

        patient = PatientFactory(laboratory=laboratory)
        order = TestOrderFactory(laboratory=laboratory, patient=patient)
        inv = Invoice.objects.create(
            invoice_number="INV-REF-001",
            laboratory=laboratory,
            patient=patient,
            test_order=order,
            total_amount=Decimal("200.00"),
            amount_paid=Decimal("200.00"),
            amount_due=Decimal("0.00"),
            status=Invoice.STATUS_PAID,
        )
        pay = Payment.objects.create(
            invoice=inv,
            payment_reference="PAY-REF-001",
            amount=Decimal("200.00"),
            payment_method=Payment.METHOD_CARD,
            status=Payment.STATUS_COMPLETED,
        )
        refund = Refund.objects.create(
            payment=pay,
            refund_reference="REF-UNIT-001",
            amount=Decimal("100.00"),
            reason="Duplicate charge",
            requested_by=accountant_user,
        )
        assert refund.status == Refund.STATUS_PENDING
