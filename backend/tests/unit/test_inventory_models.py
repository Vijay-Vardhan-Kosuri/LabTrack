"""Unit tests for Inventory models."""
import datetime
from decimal import Decimal
import pytest
from apps.inventory.models import InventoryBatch, InventoryItem, Supplier


@pytest.mark.django_db
class TestInventoryModels:
    def test_inventory_item_and_batch(self, laboratory):
        supplier = Supplier.objects.create(
            laboratory=laboratory,
            name="BioReagents Pvt Ltd",
            contact_person="Rohan",
            phone="+91-9800012345",
        )
        item = InventoryItem.objects.create(
            laboratory=laboratory,
            name="Glucose Reagent Kit",
            item_code="RGT-UNIT-001",
            category="reagent",
            unit_of_measure="mL",
            minimum_stock_level=50,
            current_stock_quantity=100,
        )
        batch = InventoryBatch.objects.create(
            item=item,
            supplier=supplier,
            batch_number="BATCH-2026-A",
            quantity_received=100,
            quantity_remaining=100,
            unit_price=Decimal("12.50"),
            expiry_date=datetime.date.today() + datetime.timedelta(days=365),
        )
        assert batch.quantity_remaining == 100
        assert item.current_stock_quantity == 100
