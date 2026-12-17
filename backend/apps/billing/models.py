"""
LabTrack Billing Models
Invoices, payments, and refunds.
"""
from decimal import Decimal
from django.db import models
from django.core.validators import MinValueValidator
from django.utils import timezone
from apps.core.models import UUIDTimestampedModel


class TaxConfiguration(UUIDTimestampedModel):
    """Laboratory-specific tax configuration."""
    laboratory = models.ForeignKey("laboratory.Laboratory", on_delete=models.CASCADE, related_name="tax_configs")
    name = models.CharField(max_length=100)  # e.g., "GST", "Service Tax"
    rate = models.DecimalField(max_digits=5, decimal_places=2)  # Percentage
    is_active = models.BooleanField(default=True)
    effective_from = models.DateField()
    effective_until = models.DateField(null=True, blank=True)

    class Meta:
        db_table = "billing_tax_configurations"


class Invoice(UUIDTimestampedModel):
    """Financial invoice for a test order."""
    STATUS_DRAFT = "draft"
    STATUS_ISSUED = "issued"
    STATUS_PAID = "paid"
    STATUS_PARTIAL = "partially_paid"
    STATUS_OVERDUE = "overdue"
    STATUS_CANCELLED = "cancelled"
    STATUS_REFUNDED = "refunded"
    STATUS_CHOICES = [
        (STATUS_DRAFT, "Draft"),
        (STATUS_ISSUED, "Issued"),
        (STATUS_PAID, "Paid"),
        (STATUS_PARTIAL, "Partially Paid"),
        (STATUS_OVERDUE, "Overdue"),
        (STATUS_CANCELLED, "Cancelled"),
        (STATUS_REFUNDED, "Refunded"),
    ]

    invoice_number = models.CharField(max_length=30, unique=True, db_index=True)
    laboratory = models.ForeignKey("laboratory.Laboratory", on_delete=models.PROTECT, related_name="invoices")
    patient = models.ForeignKey("patients.Patient", on_delete=models.PROTECT, related_name="invoices")
    test_order = models.OneToOneField(
        "test_catalog.TestOrder", on_delete=models.PROTECT, related_name="invoice"
    )
    created_by = models.ForeignKey(
        "accounts.User", null=True, on_delete=models.SET_NULL, related_name="created_invoices"
    )

    # Amounts
    subtotal = models.DecimalField(max_digits=10, decimal_places=2, default=Decimal("0.00"))
    discount_amount = models.DecimalField(max_digits=10, decimal_places=2, default=Decimal("0.00"))
    discount_reason = models.CharField(max_length=255, blank=True)
    discount_authorized_by = models.ForeignKey(
        "accounts.User", null=True, blank=True, on_delete=models.SET_NULL, related_name="authorized_discounts"
    )
    tax_amount = models.DecimalField(max_digits=10, decimal_places=2, default=Decimal("0.00"))
    total_amount = models.DecimalField(max_digits=10, decimal_places=2, default=Decimal("0.00"))
    amount_paid = models.DecimalField(max_digits=10, decimal_places=2, default=Decimal("0.00"))
    amount_due = models.DecimalField(max_digits=10, decimal_places=2, default=Decimal("0.00"))

    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default=STATUS_DRAFT, db_index=True)
    due_date = models.DateField(null=True, blank=True)
    notes = models.TextField(blank=True)

    class Meta:
        db_table = "billing_invoices"
        indexes = [
            models.Index(fields=["laboratory", "status"]),
            models.Index(fields=["patient", "-created_at"]),
        ]

    def __str__(self):
        return f"{self.invoice_number} - {self.patient.full_name}"

    def recalculate(self):
        """Recompute totals from items."""
        subtotal = sum(item.line_total for item in self.invoice_items.all())
        self.subtotal = subtotal
        self.total_amount = subtotal - self.discount_amount + self.tax_amount
        self.amount_due = self.total_amount - self.amount_paid
        self.save(update_fields=["subtotal", "total_amount", "amount_due"])


class InvoiceItem(UUIDTimestampedModel):
    """Line item on an invoice."""
    invoice = models.ForeignKey(Invoice, on_delete=models.CASCADE, related_name="invoice_items")
    description = models.CharField(max_length=255)
    test = models.ForeignKey(
        "test_catalog.DiagnosticTest", null=True, blank=True, on_delete=models.SET_NULL
    )
    package = models.ForeignKey(
        "test_catalog.TestPackage", null=True, blank=True, on_delete=models.SET_NULL
    )
    quantity = models.PositiveIntegerField(default=1)
    unit_price = models.DecimalField(max_digits=10, decimal_places=2)
    discount = models.DecimalField(max_digits=10, decimal_places=2, default=Decimal("0.00"))

    class Meta:
        db_table = "billing_invoice_items"

    @property
    def line_total(self):
        return (self.unit_price * self.quantity) - self.discount


class Payment(UUIDTimestampedModel):
    """Records a payment against an invoice."""
    METHOD_CASH = "cash"
    METHOD_CARD = "card"
    METHOD_UPI = "upi"
    METHOD_NEFT = "neft"
    METHOD_CHEQUE = "cheque"
    METHOD_INSURANCE = "insurance"
    METHOD_CHOICES = [
        (METHOD_CASH, "Cash"),
        (METHOD_CARD, "Card"),
        (METHOD_UPI, "UPI"),
        (METHOD_NEFT, "NEFT/RTGS"),
        (METHOD_CHEQUE, "Cheque"),
        (METHOD_INSURANCE, "Insurance"),
    ]

    STATUS_PENDING = "pending"
    STATUS_COMPLETED = "completed"
    STATUS_FAILED = "failed"
    STATUS_REFUNDED = "refunded"
    STATUS_CHOICES = [
        (STATUS_PENDING, "Pending"),
        (STATUS_COMPLETED, "Completed"),
        (STATUS_FAILED, "Failed"),
        (STATUS_REFUNDED, "Refunded"),
    ]

    invoice = models.ForeignKey(Invoice, on_delete=models.PROTECT, related_name="payments")
    payment_reference = models.CharField(max_length=50, unique=True, db_index=True)
    amount = models.DecimalField(max_digits=10, decimal_places=2, validators=[MinValueValidator(Decimal("0.01"))])
    payment_method = models.CharField(max_length=20, choices=METHOD_CHOICES)
    status = models.CharField(max_length=15, choices=STATUS_CHOICES, default=STATUS_PENDING)
    transaction_id = models.CharField(max_length=100, blank=True)
    notes = models.CharField(max_length=255, blank=True)
    recorded_by = models.ForeignKey(
        "accounts.User", null=True, on_delete=models.SET_NULL, related_name="recorded_payments"
    )
    paid_at = models.DateTimeField(default=timezone.now)

    class Meta:
        db_table = "billing_payments"
        indexes = [
            models.Index(fields=["invoice", "status"]),
        ]


class Refund(UUIDTimestampedModel):
    """Records a refund against a payment."""
    STATUS_PENDING = "pending"
    STATUS_APPROVED = "approved"
    STATUS_PROCESSED = "processed"
    STATUS_REJECTED = "rejected"
    STATUS_CHOICES = [
        (STATUS_PENDING, "Pending"),
        (STATUS_APPROVED, "Approved"),
        (STATUS_PROCESSED, "Processed"),
        (STATUS_REJECTED, "Rejected"),
    ]

    payment = models.ForeignKey(Payment, on_delete=models.PROTECT, related_name="refunds")
    refund_reference = models.CharField(max_length=50, unique=True)
    amount = models.DecimalField(max_digits=10, decimal_places=2, validators=[MinValueValidator(Decimal("0.01"))])
    reason = models.TextField()
    status = models.CharField(max_length=15, choices=STATUS_CHOICES, default=STATUS_PENDING)
    requested_by = models.ForeignKey(
        "accounts.User", on_delete=models.PROTECT, related_name="requested_refunds"
    )
    approved_by = models.ForeignKey(
        "accounts.User", null=True, blank=True, on_delete=models.SET_NULL, related_name="approved_refunds"
    )
    processed_at = models.DateTimeField(null=True, blank=True)
    notes = models.TextField(blank=True)

    class Meta:
        db_table = "billing_refunds"
