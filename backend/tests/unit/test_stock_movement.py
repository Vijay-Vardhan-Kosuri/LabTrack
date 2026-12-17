"""Unit tests for Supplier and StockMovement models."""
import pytest
from apps.inventory.models import InventoryItem, StockMovement, Supplier


@pytest.mark.django_db
class TestStockMovementUnit:
    def test_stock_movement_creation(self, laboratory, inventory_manager_user):
        Supplier.objects.create(
            laboratory=laboratory,
            name="MedSupply",
            contact_person="Raj",
            phone="+91-9800099999",
        )
        item = InventoryItem.objects.create(
            laboratory=laboratory,
            name="Gloves",
            item_code="GLV-001",
            category="consumable",
            unit_of_measure="boxes",
            minimum_stock_level=10,
            current_stock_quantity=25,
        )
        mv = StockMovement.objects.create(
            item=item,
            movement_type="receipt",
            quantity=25,
            performed_by=inventory_manager_user,
            notes="Initial stock",
        )
        assert mv.quantity == 25
        assert not item.is_low_stock
