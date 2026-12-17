"""Integration test for billing payment and refund workflow."""
from decimal import Decimal
import pytest
from apps.billing.models import Invoice, Payment, Refund
from tests.factories import PatientFactory, TestOrderFactory


@pytest.mark.django_db
class TestBillingRefundWorkflow:
    def test_full_payment_and_refund_request(
        self, auth_client_factory, accountant_user, laboratory
    ):
        patient = PatientFactory(laboratory=laboratory)
        order = TestOrderFactory(laboratory=laboratory, patient=patient)
        inv = Invoice.objects.create(
            invoice_number="INV-INT-001",
            laboratory=laboratory,
            patient=patient,
            test_order=order,
            subtotal=Decimal("800.00"),
            total_amount=Decimal("800.00"),
            amount_due=Decimal("800.00"),
            status=Invoice.STATUS_ISSUED,
        )
        client = auth_client_factory(accountant_user)
        pay_resp = client.post(
            f"/api/v1/billing/invoices/{inv.id}/record_payment/",
            {"amount": "800.00", "payment_method": "card"},
            format="json",
        )
        assert pay_resp.status_code == 201
        inv.refresh_from_db()
        assert inv.status == Invoice.STATUS_PAID
        assert inv.amount_due == Decimal("0.00")

        payment = inv.payments.first()
        refund = Refund.objects.create(
            payment=payment,
            refund_reference="REF-INT-001",
            amount=Decimal("200.00"),
            reason="Test cancelled",
            requested_by=accountant_user,
        )
        assert refund.status == Refund.STATUS_PENDING
