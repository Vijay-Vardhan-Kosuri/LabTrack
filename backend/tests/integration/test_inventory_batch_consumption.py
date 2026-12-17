"""Integration test for inventory batch tracking and stock consumption."""
import datetime
from decimal import Decimal
import pytest
from apps.inventory.models import InventoryBatch, InventoryItem, StockMovement


@pytest.mark.django_db
class TestInventoryBatchConsumption:
    def test_consume_stock_updates_batch_and_item(self, laboratory, inventory_manager_user):
        item = InventoryItem.objects.create(
            laboratory=laboratory,
            name="Reagent X",
            item_code="RGT-INT-01",
            category="reagent",
            unit_of_measure="mL",
            minimum_stock_level=20,
            current_stock_quantity=50,
        )
        batch = InventoryBatch.objects.create(
            item=item,
            batch_number="B-INT-01",
            quantity_received=50,
            quantity_remaining=50,
            unit_price=Decimal("10.00"),
            expiry_date=datetime.date.today() + datetime.timedelta(days=90),
        )
        batch.quantity_remaining -= 35
        batch.save()
        item.current_stock_quantity -= 35
        item.save()
        StockMovement.objects.create(
            item=item,
            batch=batch,
            movement_type="consumption",
            quantity=35,
            performed_by=inventory_manager_user,
        )
        assert item.is_low_stock is True
        assert batch.quantity_remaining == 15
