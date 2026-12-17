"""Unit tests for PurchaseOrder and PurchaseOrderItem models."""
from decimal import Decimal
import pytest
from apps.inventory.models import InventoryItem, PurchaseOrder, PurchaseOrderItem, Supplier


@pytest.mark.django_db
class TestPurchaseOrderModel:
    def test_purchase_order_and_item(self, laboratory, inventory_manager_user):
        sup = Supplier.objects.create(
            laboratory=laboratory, name="LabChem", contact_person="Ali", phone="+91-9800003333"
        )
        item = InventoryItem.objects.create(
            laboratory=laboratory,
            name="Alcohol Swabs",
            item_code="SWB-001",
            category="consumable",
            unit_of_measure="packs",
        )
        po = PurchaseOrder.objects.create(
            laboratory=laboratory,
            po_number="PO-2026-001",
            supplier=sup,
            requested_by=inventory_manager_user,
            status="draft",
        )
        po_item = PurchaseOrderItem.objects.create(
            purchase_order=po,
            inventory_item=item,
            quantity_ordered=50,
            unit_price=Decimal("45.00"),
        )
        assert po_item.quantity_ordered == 50
        assert po_item.line_total == Decimal("2250.00")
        assert po.order_items.count() == 1
