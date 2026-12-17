"""
LabTrack Equipment Views
"""

import logging

from django_filters.rest_framework import DjangoFilterBackend
from rest_framework import status, viewsets
from rest_framework.decorators import action
from rest_framework.filters import OrderingFilter, SearchFilter
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response

from apps.accounts.constants import Role
from apps.core.permissions import IsLabAdmin, IsLabStaff

from .models import Equipment, EquipmentCalibration, EquipmentMaintenance
from .serializers import (
    EquipmentCalibrationSerializer,
    EquipmentMaintenanceSerializer,
    EquipmentSerializer,
)

logger = logging.getLogger("apps.equipment")


def _get_lab_ids(user):
    if user.has_role(Role.SUPER_ADMIN):
        return None
    return list(user.laboratory_memberships.filter(is_active=True).values_list("laboratory_id", flat=True))


class EquipmentViewSet(viewsets.ModelViewSet):
    """CRUD and lifecycle actions for laboratory equipment."""

    serializer_class = EquipmentSerializer
    filter_backends = [DjangoFilterBackend, SearchFilter, OrderingFilter]
    filterset_fields = ["category", "status", "is_active", "department"]
    search_fields = ["name", "equipment_code", "serial_number", "manufacturer"]
    ordering_fields = ["name", "equipment_code", "created_at"]
    ordering = ["name"]

    def get_permissions(self):
        if self.action in [
            "create",
            "update",
            "partial_update",
            "destroy",
            "mark_maintenance",
            "mark_active",
            "record_calibration",
        ]:
            return [IsAuthenticated(), IsLabAdmin()]
        return [IsAuthenticated(), IsLabStaff()]

    def get_queryset(self):
        lab_ids = _get_lab_ids(self.request.user)
        qs = Equipment.objects.select_related("laboratory", "department")
        if lab_ids is None:
            return qs
        return qs.filter(laboratory__in=lab_ids)

    @action(detail=True, methods=["post"], permission_classes=[IsAuthenticated, IsLabAdmin])
    def mark_maintenance(self, request, pk=None):
        """Set equipment status to 'under_maintenance'."""
        equipment = self.get_object()
        equipment.status = Equipment.STATUS_MAINTENANCE
        equipment.save(update_fields=["status"])
        return Response(
            {"success": True, "data": EquipmentSerializer(equipment).data},
            status=status.HTTP_200_OK,
        )

    @action(detail=True, methods=["post"], permission_classes=[IsAuthenticated, IsLabAdmin])
    def mark_active(self, request, pk=None):
        """Return equipment to active status."""
        equipment = self.get_object()
        if equipment.status == Equipment.STATUS_DECOMMISSIONED:
            return Response(
                {"success": False, "detail": "Decommissioned equipment cannot be reactivated."},
                status=status.HTTP_400_BAD_REQUEST,
            )
        equipment.status = Equipment.STATUS_ACTIVE
        equipment.is_active = True
        equipment.save(update_fields=["status", "is_active"])
        return Response(
            {"success": True, "data": EquipmentSerializer(equipment).data},
            status=status.HTTP_200_OK,
        )

    @action(detail=True, methods=["post"], permission_classes=[IsAuthenticated, IsLabAdmin])
    def record_calibration(self, request, pk=None):
        """Record a calibration event for this equipment."""
        equipment = self.get_object()
        serializer = EquipmentCalibrationSerializer(data={**request.data, "equipment": str(equipment.id)})
        if not serializer.is_valid():
            return Response(
                {"success": False, "detail": serializer.errors},
                status=status.HTTP_400_BAD_REQUEST,
            )
        calibration = serializer.save()
        return Response(
            {"success": True, "data": EquipmentCalibrationSerializer(calibration).data},
            status=status.HTTP_201_CREATED,
        )


class EquipmentMaintenanceViewSet(viewsets.ModelViewSet):
    """CRUD for equipment maintenance records."""

    serializer_class = EquipmentMaintenanceSerializer
    filter_backends = [DjangoFilterBackend, OrderingFilter]
    filterset_fields = ["equipment", "maintenance_type", "status"]
    ordering_fields = ["performed_at"]
    ordering = ["-performed_at"]

    def get_permissions(self):
        if self.action in ["create", "update", "partial_update", "destroy"]:
            return [IsAuthenticated(), IsLabAdmin()]
        return [IsAuthenticated(), IsLabStaff()]

    def get_queryset(self):
        lab_ids = _get_lab_ids(self.request.user)
        qs = EquipmentMaintenance.objects.select_related("equipment", "performed_by_user")
        if lab_ids is None:
            return qs
        return qs.filter(equipment__laboratory__in=lab_ids)


class EquipmentCalibrationViewSet(viewsets.ModelViewSet):
    """CRUD for equipment calibration records."""

    serializer_class = EquipmentCalibrationSerializer
    filter_backends = [DjangoFilterBackend, OrderingFilter]
    filterset_fields = ["equipment", "result"]
    ordering_fields = ["calibration_date"]
    ordering = ["-calibration_date"]

    def get_permissions(self):
        if self.action in ["create", "update", "partial_update", "destroy"]:
            return [IsAuthenticated(), IsLabAdmin()]
        return [IsAuthenticated(), IsLabStaff()]

    def get_queryset(self):
        lab_ids = _get_lab_ids(self.request.user)
        qs = EquipmentCalibration.objects.select_related("equipment")
        if lab_ids is None:
            return qs
        return qs.filter(equipment__laboratory__in=lab_ids)
