"""
LabTrack Inventory Views
"""
import uuid
import logging
from django.utils import timezone
from django.db import transaction
from rest_framework import viewsets, status
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
from django_filters.rest_framework import DjangoFilterBackend
from rest_framework.filters import SearchFilter, OrderingFilter

from .models import (
    Supplier, InventoryItem, InventoryBatch, StockMovement, PurchaseOrder, PurchaseOrderItem
)
from .serializers import (
    SupplierSerializer, InventoryItemSerializer, InventoryBatchSerializer,
    StockMovementSerializer, PurchaseOrderSerializer, PurchaseOrderItemSerializer,
)
from apps.core.permissions import IsInventoryManager, IsLabStaff
from apps.accounts.constants import Role

logger = logging.getLogger("apps.inventory")


def _get_lab_ids(user):
    if user.has_role(Role.SUPER_ADMIN):
        return None
    return list(
        user.laboratory_memberships.filter(is_active=True).values_list("laboratory_id", flat=True)
    )


class SupplierViewSet(viewsets.ModelViewSet):
    """CRUD for inventory suppliers."""

    serializer_class = SupplierSerializer
    filter_backends = [DjangoFilterBackend, SearchFilter, OrderingFilter]
    filterset_fields = ["is_active"]
    search_fields = ["name", "contact_person", "email"]
    ordering_fields = ["name"]
    ordering = ["name"]

    def get_permissions(self):
        if self.action in ["create", "update", "partial_update", "destroy"]:
            return [IsAuthenticated(), IsInventoryManager()]
        return [IsAuthenticated(), IsLabStaff()]

    def get_queryset(self):
        lab_ids = _get_lab_ids(self.request.user)
        qs = Supplier.objects.all()
        if lab_ids is None:
            return qs
        return qs.filter(laboratory__in=lab_ids)


class InventoryItemViewSet(viewsets.ModelViewSet):
    """CRUD for inventory item definitions with a low-stock list action."""

    serializer_class = InventoryItemSerializer
    filter_backends = [DjangoFilterBackend, SearchFilter, OrderingFilter]
    filterset_fields = ["category", "is_active"]
    search_fields = ["name", "item_code", "description"]
    ordering_fields = ["name", "item_code", "current_stock_quantity"]
    ordering = ["name"]

    def get_permissions(self):
        if self.action in ["create", "update", "partial_update", "destroy"]:
            return [IsAuthenticated(), IsInventoryManager()]
        return [IsAuthenticated(), IsLabStaff()]

    def get_queryset(self):
        lab_ids = _get_lab_ids(self.request.user)
        qs = InventoryItem.objects.select_related("laboratory")
        if lab_ids is None:
            return qs
        return qs.filter(laboratory__in=lab_ids)

    @action(detail=False, methods=["get"])
    def low_stock(self, request):
        """List items whose current stock falls below minimum_stock_level."""
        from django.db.models import F
        qs = self.get_queryset().filter(
            current_stock_quantity__lt=F("minimum_stock_level"),
            is_active=True,
        )
        serializer = self.get_serializer(qs, many=True)
        return Response({"success": True, "data": serializer.data}, status=status.HTTP_200_OK)


class InventoryBatchViewSet(viewsets.ModelViewSet):
    """CRUD for received inventory batches."""

    serializer_class = InventoryBatchSerializer
    filter_backends = [DjangoFilterBackend, SearchFilter, OrderingFilter]
    filterset_fields = ["item", "supplier", "is_active"]
    search_fields = ["batch_number", "lot_number"]
    ordering_fields = ["received_at", "expiry_date"]
    ordering = ["-received_at"]

    def get_permissions(self):
        if self.action in ["create", "update", "partial_update", "destroy"]:
            return [IsAuthenticated(), IsInventoryManager()]
        return [IsAuthenticated(), IsLabStaff()]

    def get_queryset(self):
        lab_ids = _get_lab_ids(self.request.user)
        qs = InventoryBatch.objects.select_related("item", "supplier", "received_by")
        if lab_ids is None:
            return qs
        return qs.filter(item__laboratory__in=lab_ids)

    @transaction.atomic
    def perform_create(self, serializer):
        """When a batch is created, also update the item's current stock quantity."""
        batch = serializer.save(received_by=self.request.user)
        item = batch.item
        item.current_stock_quantity += batch.quantity_received
        item.save(update_fields=["current_stock_quantity"])

        StockMovement.objects.create(
            item=item,
            batch=batch,
            movement_type="receipt",
            quantity=batch.quantity_received,
            reason="Batch received",
            performed_by=self.request.user,
        )


class StockMovementViewSet(viewsets.ModelViewSet):
    """CRUD and consumption recording for stock movements."""

    serializer_class = StockMovementSerializer
    filter_backends = [DjangoFilterBackend, OrderingFilter]
    filterset_fields = ["item", "movement_type", "batch"]
    ordering_fields = ["performed_at"]
    ordering = ["-performed_at"]

    def get_permissions(self):
        if self.action in ["create", "update", "partial_update", "destroy", "record_consumption"]:
            return [IsAuthenticated(), IsInventoryManager()]
        return [IsAuthenticated(), IsLabStaff()]

    def get_queryset(self):
        lab_ids = _get_lab_ids(self.request.user)
        qs = StockMovement.objects.select_related("item", "batch", "performed_by")
        if lab_ids is None:
            return qs
        return qs.filter(item__laboratory__in=lab_ids)

    def perform_create(self, serializer):
        serializer.save(performed_by=self.request.user)

    @action(detail=False, methods=["post"], permission_classes=[IsAuthenticated, IsInventoryManager])
    @transaction.atomic
    def record_consumption(self, request):
        """Record consumption of an inventory item and update stock."""
        item_id = request.data.get("item")
        quantity = request.data.get("quantity")
        reason = request.data.get("reason", "Test consumption")
        reference_id = request.data.get("reference_id", "")
        notes = request.data.get("notes", "")

        if not item_id or not quantity:
            return Response(
                {"success": False, "detail": "item and quantity are required."},
                status=status.HTTP_400_BAD_REQUEST,
            )

        try:
            quantity = int(quantity)
            if quantity <= 0:
                raise ValueError
        except (ValueError, TypeError):
            return Response(
                {"success": False, "detail": "quantity must be a positive integer."},
                status=status.HTTP_400_BAD_REQUEST,
            )

        try:
            item = InventoryItem.objects.select_for_update().get(id=item_id)
        except InventoryItem.DoesNotExist:
            return Response(
                {"success": False, "detail": "Inventory item not found."},
                status=status.HTTP_404_NOT_FOUND,
            )

        if item.current_stock_quantity < quantity:
            return Response(
                {
                    "success": False,
                    "detail": f"Insufficient stock. Available: {item.current_stock_quantity}.",
                },
                status=status.HTTP_400_BAD_REQUEST,
            )

        movement = StockMovement.objects.create(
            item=item,
            movement_type="consumption",
            quantity=-quantity,
            reason=reason,
            performed_by=request.user,
            reference_id=reference_id,
            notes=notes,
        )

        item.current_stock_quantity -= quantity
        item.save(update_fields=["current_stock_quantity"])

        return Response(
            {"success": True, "data": StockMovementSerializer(movement).data},
            status=status.HTTP_201_CREATED,
        )


class PurchaseOrderViewSet(viewsets.ModelViewSet):
    """CRUD and lifecycle actions for purchase orders."""

    serializer_class = PurchaseOrderSerializer
    filter_backends = [DjangoFilterBackend, SearchFilter, OrderingFilter]
    filterset_fields = ["status", "supplier"]
    search_fields = ["po_number"]
    ordering_fields = ["created_at", "expected_delivery"]
    ordering = ["-created_at"]

    def get_permissions(self):
        if self.action in ["create", "update", "partial_update", "destroy",
                            "submit", "receive", "cancel"]:
            return [IsAuthenticated(), IsInventoryManager()]
        return [IsAuthenticated(), IsLabStaff()]

    def get_queryset(self):
        lab_ids = _get_lab_ids(self.request.user)
        qs = PurchaseOrder.objects.select_related("laboratory", "supplier", "requested_by", "approved_by")
        if lab_ids is None:
            return qs
        return qs.filter(laboratory__in=lab_ids)

    def perform_create(self, serializer):
        po_number = f"PO-{uuid.uuid4().hex[:8].upper()}"
        serializer.save(requested_by=self.request.user, po_number=po_number)

    @action(detail=True, methods=["post"])
    def submit(self, request, pk=None):
        """Submit a draft PO for procurement."""
        po = self.get_object()
        if po.status != PurchaseOrder.STATUS_DRAFT:
            return Response(
                {"success": False, "detail": "Only draft purchase orders can be submitted."},
                status=status.HTTP_400_BAD_REQUEST,
            )
        po.status = PurchaseOrder.STATUS_SUBMITTED
        po.save(update_fields=["status"])
        return Response({"success": True, "data": PurchaseOrderSerializer(po).data})

    @action(detail=True, methods=["post"])
    @transaction.atomic
    def receive(self, request, pk=None):
        """Mark a PO as received and update inventory for each line item."""
        po = self.get_object()
        if po.status != PurchaseOrder.STATUS_SUBMITTED:
            return Response(
                {"success": False, "detail": "Only submitted purchase orders can be received."},
                status=status.HTTP_400_BAD_REQUEST,
            )
        po.status = PurchaseOrder.STATUS_RECEIVED
        po.approved_by = request.user
        po.save(update_fields=["status", "approved_by"])

        for item_line in po.order_items.select_related("inventory_item"):
            item = item_line.inventory_item
            item.current_stock_quantity += item_line.quantity_ordered
            item.save(update_fields=["current_stock_quantity"])

            StockMovement.objects.create(
                item=item,
                movement_type="receipt",
                quantity=item_line.quantity_ordered,
                reason=f"Purchase order {po.po_number}",
                performed_by=request.user,
                reference_id=str(po.id),
            )

        return Response({"success": True, "data": PurchaseOrderSerializer(po).data})

    @action(detail=True, methods=["post"])
    def cancel(self, request, pk=None):
        """Cancel a draft or submitted PO."""
        po = self.get_object()
        if po.status == PurchaseOrder.STATUS_RECEIVED:
            return Response(
                {"success": False, "detail": "Received purchase orders cannot be cancelled."},
                status=status.HTTP_400_BAD_REQUEST,
            )
        po.status = PurchaseOrder.STATUS_CANCELLED
        po.save(update_fields=["status"])
        return Response({"success": True, "data": PurchaseOrderSerializer(po).data})
