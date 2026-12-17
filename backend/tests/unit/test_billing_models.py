"""Unit tests for Billing Invoice, InvoiceItem, and Payment models."""
from decimal import Decimal
import pytest
from apps.billing.models import Invoice, InvoiceItem, Payment
from tests.factories import DiagnosticTestFactory, LaboratoryFactory, PatientFactory, TestOrderFactory


@pytest.mark.django_db
class TestBillingModels:
    def test_invoice_recalculate_totals(self):
        lab = LaboratoryFactory()
        patient = PatientFactory(laboratory=lab)
        order = TestOrderFactory(laboratory=lab, patient=patient)
        test = DiagnosticTestFactory(laboratory=lab, price=Decimal("600.00"))

        invoice = Invoice.objects.create(
            invoice_number="INV-UNIT-001",
            laboratory=lab,
            patient=patient,
            test_order=order,
            discount_amount=Decimal("50.00"),
            tax_amount=Decimal("25.00"),
        )
        InvoiceItem.objects.create(
            invoice=invoice,
            description=test.name,
            test=test,
            quantity=1,
            unit_price=Decimal("600.00"),
        )
        invoice.recalculate()
        assert invoice.subtotal == Decimal("600.00")
        assert invoice.total_amount == Decimal("575.00")
        assert invoice.amount_due == Decimal("575.00")

    def test_payment_creation(self):
        lab = LaboratoryFactory()
        patient = PatientFactory(laboratory=lab)
        order = TestOrderFactory(laboratory=lab, patient=patient)
        invoice = Invoice.objects.create(
            invoice_number="INV-UNIT-002",
            laboratory=lab,
            patient=patient,
            test_order=order,
            total_amount=Decimal("500.00"),
            amount_due=Decimal("500.00"),
        )
        payment = Payment.objects.create(
            invoice=invoice,
            payment_reference="PAY-UNIT-001",
            amount=Decimal("500.00"),
            payment_method=Payment.METHOD_UPI,
            status=Payment.STATUS_COMPLETED,
        )
        assert payment.amount == Decimal("500.00")
        assert payment.payment_method == "upi"
