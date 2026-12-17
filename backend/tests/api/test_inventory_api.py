"""API tests for Inventory endpoints."""
import pytest


@pytest.mark.django_db
class TestInventoryAPI:
    def test_inventory_manager_creates_and_lists_items(
        self, auth_client_factory, inventory_manager_user, laboratory
    ):
        client = auth_client_factory(inventory_manager_user)
        resp = client.post(
            "/api/v1/inventory/items/",
            {
                "laboratory": str(laboratory.id),
                "item_code": "INV-API-001",
                "name": "EDTA Vacutainer Tubes",
                "category": "consumable",
                "unit_of_measure": "tubes",
                "minimum_stock_level": 100,
                "current_stock_quantity": 250,
            },
            format="json",
        )
        assert resp.status_code == 201
        list_resp = client.get("/api/v1/inventory/items/")
        assert list_resp.status_code == 200
        assert list_resp.json()["count"] >= 1
