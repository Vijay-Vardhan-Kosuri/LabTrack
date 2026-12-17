from django.urls import include, path

from rest_framework.routers import DefaultRouter

from .views import (
    InventoryBatchViewSet,
    InventoryItemViewSet,
    PurchaseOrderViewSet,
    StockMovementViewSet,
    SupplierViewSet,
)

router = DefaultRouter()
router.register(r"suppliers", SupplierViewSet, basename="supplier")
router.register(r"items", InventoryItemViewSet, basename="inventory-item")
router.register(r"batches", InventoryBatchViewSet, basename="inventory-batch")
router.register(r"stock-movements", StockMovementViewSet, basename="stock-movement")
router.register(r"purchase-orders", PurchaseOrderViewSet, basename="purchase-order")

urlpatterns = [
    path("", include(router.urls)),
]
