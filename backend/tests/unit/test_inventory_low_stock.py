"""Unit tests for InventoryItem low-stock detection."""
import pytest
from apps.inventory.models import InventoryItem


@pytest.mark.django_db
class TestInventoryLowStockUnit:
    def test_low_stock_property(self, laboratory):
        item = InventoryItem.objects.create(
            laboratory=laboratory,
            name="Pipette Tips",
            item_code="TIP-001",
            category="consumable",
            unit_of_measure="boxes",
            minimum_stock_level=20,
            current_stock_quantity=15,
        )
        assert item.is_low_stock is True
        item.current_stock_quantity = 25
        item.save()
        assert item.is_low_stock is False
