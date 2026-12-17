"""
LabTrack Billing Serializers
"""

from decimal import Decimal

from rest_framework import serializers

from .models import Invoice, InvoiceItem, Payment, Refund, TaxConfiguration


class TaxConfigurationSerializer(serializers.ModelSerializer):
    class Meta:
        model = TaxConfiguration
        fields = ["id", "laboratory", "name", "rate", "is_active", "effective_from", "effective_until"]
        read_only_fields = ["id"]


class InvoiceItemSerializer(serializers.ModelSerializer):
    line_total = serializers.DecimalField(max_digits=10, decimal_places=2, read_only=True)

    class Meta:
        model = InvoiceItem
        fields = ["id", "description", "test", "package", "quantity", "unit_price", "discount", "line_total"]
        read_only_fields = ["id"]


class PaymentSerializer(serializers.ModelSerializer):
    class Meta:
        model = Payment
        fields = [
            "id",
            "invoice",
            "payment_reference",
            "amount",
            "payment_method",
            "status",
            "transaction_id",
            "notes",
            "recorded_by",
            "paid_at",
        ]
        read_only_fields = ["id", "payment_reference", "recorded_by", "paid_at"]


class RefundSerializer(serializers.ModelSerializer):
    class Meta:
        model = Refund
        fields = [
            "id",
            "payment",
            "refund_reference",
            "amount",
            "reason",
            "status",
            "requested_by",
            "approved_by",
            "processed_at",
            "notes",
        ]
        read_only_fields = ["id", "refund_reference", "requested_by", "processed_at"]


class InvoiceSerializer(serializers.ModelSerializer):
    invoice_items = InvoiceItemSerializer(many=True, read_only=True)
    payments = PaymentSerializer(many=True, read_only=True)
    patient_name = serializers.CharField(source="patient.full_name", read_only=True)

    class Meta:
        model = Invoice
        fields = [
            "id",
            "invoice_number",
            "laboratory",
            "patient",
            "patient_name",
            "test_order",
            "created_by",
            "subtotal",
            "discount_amount",
            "discount_reason",
            "tax_amount",
            "total_amount",
            "amount_paid",
            "amount_due",
            "status",
            "due_date",
            "notes",
            "invoice_items",
            "payments",
            "created_at",
            "updated_at",
        ]
        read_only_fields = [
            "id",
            "invoice_number",
            "created_by",
            "amount_paid",
            "amount_due",
            "created_at",
            "updated_at",
        ]


class InvoiceListSerializer(serializers.ModelSerializer):
    patient_name = serializers.CharField(source="patient.full_name", read_only=True)

    class Meta:
        model = Invoice
        fields = [
            "id",
            "invoice_number",
            "patient_name",
            "total_amount",
            "amount_due",
            "status",
            "created_at",
        ]


class RecordPaymentSerializer(serializers.Serializer):
    """Record a payment against an invoice."""

    amount = serializers.DecimalField(max_digits=10, decimal_places=2, min_value=Decimal("0.01"))
    payment_method = serializers.ChoiceField(choices=Payment.METHOD_CHOICES)
    transaction_id = serializers.CharField(max_length=100, required=False, allow_blank=True)
    notes = serializers.CharField(max_length=255, required=False, allow_blank=True)

    def validate_amount(self, value):
        invoice = self.context.get("invoice")
        if invoice and value > invoice.amount_due:
            raise serializers.ValidationError(
                f"Payment amount ({value}) exceeds the amount due ({invoice.amount_due})."
            )
        return value


class ApplyDiscountSerializer(serializers.Serializer):
    discount_amount = serializers.DecimalField(max_digits=10, decimal_places=2, min_value=Decimal("0.00"))
    discount_reason = serializers.CharField(max_length=255)
