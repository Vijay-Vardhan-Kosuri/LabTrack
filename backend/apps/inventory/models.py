"""
LabTrack Inventory Models
Tracks reagents, consumables, and purchase orders for a laboratory.
"""
from decimal import Decimal
from django.db import models
from django.utils import timezone
from apps.core.models import UUIDTimestampedModel


class Supplier(UUIDTimestampedModel):
    """A vendor that supplies inventory items to the laboratory."""

    laboratory = models.ForeignKey(
        "laboratory.Laboratory", on_delete=models.CASCADE, related_name="suppliers"
    )
    name = models.CharField(max_length=200)
    contact_person = models.CharField(max_length=100, blank=True)
    email = models.EmailField(blank=True)
    phone = models.CharField(max_length=20, blank=True)
    address = models.TextField(blank=True)
    is_active = models.BooleanField(default=True)

    class Meta:
        db_table = "inventory_suppliers"
        ordering = ["name"]

    def __str__(self):
        return f"{self.name} ({self.laboratory.code})"


class InventoryItem(UUIDTimestampedModel):
    """The product definition (master catalogue entry) for a stockable item."""

    CATEGORY_CHOICES = [
        ("reagent", "Reagent"),
        ("consumable", "Consumable"),
        ("equipment_part", "Equipment Part"),
        ("stationery", "Stationery"),
        ("other", "Other"),
    ]

    laboratory = models.ForeignKey(
        "laboratory.Laboratory", on_delete=models.CASCADE, related_name="inventory_items"
    )
    name = models.CharField(max_length=200)
    item_code = models.CharField(max_length=50)
    category = models.CharField(max_length=20, choices=CATEGORY_CHOICES, default="other")
    unit_of_measure = models.CharField(max_length=50)
    minimum_stock_level = models.PositiveIntegerField(default=0)
    reorder_quantity = models.PositiveIntegerField(default=0)
    description = models.TextField(blank=True)
    is_active = models.BooleanField(default=True)
    current_stock_quantity = models.PositiveIntegerField(default=0)

    class Meta:
        db_table = "inventory_items"
        unique_together = [("laboratory", "item_code")]
        indexes = [
            models.Index(fields=["laboratory", "is_active"]),
            models.Index(fields=["category"]),
        ]

    def __str__(self):
        return f"{self.item_code} – {self.name}"

    @property
    def is_low_stock(self):
        return self.current_stock_quantity < self.minimum_stock_level


class InventoryBatch(UUIDTimestampedModel):
    """A specific received batch / lot of an InventoryItem."""

    item = models.ForeignKey(InventoryItem, on_delete=models.CASCADE, related_name="batches")
    batch_number = models.CharField(max_length=100)
    lot_number = models.CharField(max_length=100, blank=True)
    supplier = models.ForeignKey(
        Supplier, null=True, blank=True, on_delete=models.SET_NULL, related_name="batches"
    )
    quantity_received = models.PositiveIntegerField()
    quantity_remaining = models.PositiveIntegerField()
    unit_price = models.DecimalField(max_digits=12, decimal_places=2)
    manufactured_date = models.DateField(null=True, blank=True)
    expiry_date = models.DateField(null=True, blank=True)
    received_at = models.DateTimeField(default=timezone.now)
    received_by = models.ForeignKey(
        "accounts.User",
        null=True,
        blank=True,
        on_delete=models.SET_NULL,
        related_name="received_batches",
    )
    is_active = models.BooleanField(default=True)

    class Meta:
        db_table = "inventory_batches"
        ordering = ["-received_at"]
        indexes = [
            models.Index(fields=["item", "-received_at"]),
            models.Index(fields=["expiry_date"]),
        ]

    def __str__(self):
        return f"{self.item.item_code} batch {self.batch_number}"

    @property
    def is_expired(self):
        if self.expiry_date is None:
            return False
        return self.expiry_date < timezone.now().date()


class StockMovement(UUIDTimestampedModel):
    """Records every quantity change for an inventory item."""

    MOVEMENT_TYPE_CHOICES = [
        ("receipt", "Receipt"),
        ("consumption", "Consumption"),
        ("adjustment", "Adjustment"),
        ("transfer", "Transfer"),
        ("disposal", "Disposal"),
    ]

    item = models.ForeignKey(InventoryItem, on_delete=models.PROTECT, related_name="stock_movements")
    batch = models.ForeignKey(
        InventoryBatch, null=True, blank=True, on_delete=models.SET_NULL, related_name="stock_movements"
    )
    movement_type = models.CharField(max_length=20, choices=MOVEMENT_TYPE_CHOICES, db_index=True)
    # Positive for inbound, negative for outbound
    quantity = models.IntegerField()
    reason = models.TextField(blank=True)
    performed_by = models.ForeignKey(
        "accounts.User", on_delete=models.PROTECT, related_name="stock_movements"
    )
    performed_at = models.DateTimeField(default=timezone.now)
    # Optional reference (e.g., TestAllocation UUID)
    reference_id = models.CharField(max_length=100, blank=True)
    notes = models.TextField(blank=True)

    class Meta:
        db_table = "inventory_stock_movements"
        ordering = ["-performed_at"]
        indexes = [
            models.Index(fields=["item", "-performed_at"]),
            models.Index(fields=["movement_type"]),
        ]

    def __str__(self):
        direction = "+" if self.quantity >= 0 else ""
        return f"{self.item.item_code} {direction}{self.quantity} [{self.movement_type}]"


class PurchaseOrder(UUIDTimestampedModel):
    """A purchase order issued to a supplier."""

    STATUS_DRAFT = "draft"
    STATUS_SUBMITTED = "submitted"
    STATUS_RECEIVED = "received"
    STATUS_CANCELLED = "cancelled"

    STATUS_CHOICES = [
        (STATUS_DRAFT, "Draft"),
        (STATUS_SUBMITTED, "Submitted"),
        (STATUS_RECEIVED, "Received"),
        (STATUS_CANCELLED, "Cancelled"),
    ]

    laboratory = models.ForeignKey(
        "laboratory.Laboratory", on_delete=models.PROTECT, related_name="purchase_orders"
    )
    supplier = models.ForeignKey(Supplier, on_delete=models.PROTECT, related_name="purchase_orders")
    po_number = models.CharField(max_length=50, unique=True, db_index=True)
    status = models.CharField(max_length=15, choices=STATUS_CHOICES, default=STATUS_DRAFT, db_index=True)
    requested_by = models.ForeignKey(
        "accounts.User", on_delete=models.PROTECT, related_name="requested_purchase_orders"
    )
    approved_by = models.ForeignKey(
        "accounts.User",
        null=True,
        blank=True,
        on_delete=models.SET_NULL,
        related_name="approved_purchase_orders",
    )
    expected_delivery = models.DateField(null=True, blank=True)
    notes = models.TextField(blank=True)
    total_amount = models.DecimalField(max_digits=12, decimal_places=2, default=Decimal("0.00"))

    class Meta:
        db_table = "inventory_purchase_orders"
        ordering = ["-created_at"]
        indexes = [
            models.Index(fields=["laboratory", "status"]),
        ]

    def __str__(self):
        return f"{self.po_number} – {self.supplier.name} [{self.status}]"


class PurchaseOrderItem(UUIDTimestampedModel):
    """A single line item on a purchase order."""

    purchase_order = models.ForeignKey(
        PurchaseOrder, on_delete=models.CASCADE, related_name="order_items"
    )
    inventory_item = models.ForeignKey(
        InventoryItem, on_delete=models.PROTECT, related_name="purchase_order_items"
    )
    quantity_ordered = models.PositiveIntegerField()
    unit_price = models.DecimalField(max_digits=12, decimal_places=2)
    notes = models.CharField(max_length=255, blank=True)

    class Meta:
        db_table = "inventory_purchase_order_items"

    @property
    def line_total(self):
        return self.unit_price * self.quantity_ordered

    def __str__(self):
        return f"{self.purchase_order.po_number} – {self.inventory_item.item_code} x {self.quantity_ordered}"
