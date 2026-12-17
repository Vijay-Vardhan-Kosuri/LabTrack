"""
LabTrack Inventory Serializers
"""

from rest_framework import serializers

from .models import (
    InventoryBatch,
    InventoryItem,
    PurchaseOrder,
    PurchaseOrderItem,
    StockMovement,
    Supplier,
)


class SupplierSerializer(serializers.ModelSerializer):
    class Meta:
        model = Supplier
        fields = [
            "id",
            "laboratory",
            "name",
            "contact_person",
            "email",
            "phone",
            "address",
            "is_active",
            "created_at",
            "updated_at",
        ]
        read_only_fields = ["id", "created_at", "updated_at"]


class InventoryItemSerializer(serializers.ModelSerializer):
    """Full InventoryItem with low-stock indicator."""

    low_stock_alert = serializers.SerializerMethodField(read_only=True)
    category_display = serializers.CharField(source="get_category_display", read_only=True)

    class Meta:
        model = InventoryItem
        fields = [
            "id",
            "laboratory",
            "name",
            "item_code",
            "category",
            "category_display",
            "unit_of_measure",
            "minimum_stock_level",
            "reorder_quantity",
            "description",
            "is_active",
            "current_stock_quantity",
            "low_stock_alert",
            "created_at",
            "updated_at",
        ]
        read_only_fields = ["id", "current_stock_quantity", "created_at", "updated_at"]

    def get_low_stock_alert(self, obj):
        return obj.current_stock_quantity < obj.minimum_stock_level


class InventoryBatchSerializer(serializers.ModelSerializer):
    """Full InventoryBatch representation."""

    received_by_name = serializers.SerializerMethodField(read_only=True)
    is_expired = serializers.BooleanField(read_only=True)

    class Meta:
        model = InventoryBatch
        fields = [
            "id",
            "item",
            "batch_number",
            "lot_number",
            "supplier",
            "quantity_received",
            "quantity_remaining",
            "unit_price",
            "manufactured_date",
            "expiry_date",
            "is_expired",
            "received_at",
            "received_by",
            "received_by_name",
            "is_active",
            "created_at",
            "updated_at",
        ]
        read_only_fields = ["id", "is_expired", "created_at", "updated_at"]

    def get_received_by_name(self, obj):
        return obj.received_by.full_name if obj.received_by_id else None


class StockMovementSerializer(serializers.ModelSerializer):
    """Full StockMovement representation."""

    performed_by_name = serializers.SerializerMethodField(read_only=True)
    movement_type_display = serializers.CharField(source="get_movement_type_display", read_only=True)

    class Meta:
        model = StockMovement
        fields = [
            "id",
            "item",
            "batch",
            "movement_type",
            "movement_type_display",
            "quantity",
            "reason",
            "performed_by",
            "performed_by_name",
            "performed_at",
            "reference_id",
            "notes",
        ]
        read_only_fields = ["id", "performed_by"]

    def get_performed_by_name(self, obj):
        return obj.performed_by.full_name if obj.performed_by_id else None


class PurchaseOrderItemSerializer(serializers.ModelSerializer):
    """PurchaseOrder line item."""

    line_total = serializers.DecimalField(max_digits=12, decimal_places=2, read_only=True)

    class Meta:
        model = PurchaseOrderItem
        fields = [
            "id",
            "purchase_order",
            "inventory_item",
            "quantity_ordered",
            "unit_price",
            "line_total",
            "notes",
        ]
        read_only_fields = ["id", "line_total"]


class PurchaseOrderSerializer(serializers.ModelSerializer):
    """Full PurchaseOrder with nested items."""

    order_items = PurchaseOrderItemSerializer(many=True, read_only=True)
    status_display = serializers.CharField(source="get_status_display", read_only=True)
    requested_by_name = serializers.SerializerMethodField(read_only=True)

    class Meta:
        model = PurchaseOrder
        fields = [
            "id",
            "laboratory",
            "supplier",
            "po_number",
            "status",
            "status_display",
            "requested_by",
            "requested_by_name",
            "approved_by",
            "expected_delivery",
            "notes",
            "total_amount",
            "order_items",
            "created_at",
            "updated_at",
        ]
        read_only_fields = ["id", "po_number", "created_at", "updated_at"]

    def get_requested_by_name(self, obj):
        return obj.requested_by.full_name if obj.requested_by_id else None
