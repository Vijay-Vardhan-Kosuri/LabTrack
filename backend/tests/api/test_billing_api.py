"""API tests for Billing, Invoices, and Payments."""
from decimal import Decimal
import pytest
from apps.billing.models import Invoice
from tests.factories import PatientFactory, TestOrderFactory


@pytest.mark.django_db
class TestBillingAPI:
    def test_accountant_records_payment_and_rejects_overpayment(
        self, auth_client_factory, accountant_user, laboratory
    ):
        client = auth_client_factory(accountant_user)
        patient = PatientFactory(laboratory=laboratory)
        order = TestOrderFactory(laboratory=laboratory, patient=patient)
        invoice = Invoice.objects.create(
            invoice_number="INV-API-001",
            laboratory=laboratory,
            patient=patient,
            test_order=order,
            subtotal=Decimal("500.00"),
            total_amount=Decimal("500.00"),
            amount_due=Decimal("500.00"),
            status=Invoice.STATUS_ISSUED,
        )

        # Overpayment should fail
        over_resp = client.post(
            f"/api/v1/billing/invoices/{invoice.id}/record_payment/",
            {"amount": "600.00", "payment_method": "cash"},
            format="json",
        )
        assert over_resp.status_code == 400

        # Valid partial payment
        pay_resp = client.post(
            f"/api/v1/billing/invoices/{invoice.id}/record_payment/",
            {"amount": "200.00", "payment_method": "upi"},
            format="json",
        )
        assert pay_resp.status_code == 201
        invoice.refresh_from_db()
        assert invoice.amount_paid == Decimal("200.00")
        assert invoice.amount_due == Decimal("300.00")
        assert invoice.status == Invoice.STATUS_PARTIAL
