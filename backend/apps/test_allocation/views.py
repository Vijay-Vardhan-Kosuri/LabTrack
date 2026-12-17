"""
LabTrack Test Allocation Views
"""

import logging

from django.utils import timezone

from django_filters.rest_framework import DjangoFilterBackend
from rest_framework import status, viewsets
from rest_framework.decorators import action
from rest_framework.filters import OrderingFilter, SearchFilter
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response

from apps.accounts.constants import Role
from apps.core.permissions import IsLabAdmin, IsLabStaff, IsLabTechnician

from .models import TestAllocation
from .serializers import (
    AssignTechnicianSerializer,
    TestAllocationListSerializer,
    TestAllocationSerializer,
)

logger = logging.getLogger("apps.test_allocation")


class TestAllocationViewSet(viewsets.ModelViewSet):
    """
    Endpoints for managing test allocations.

    Lab Admins can assign technicians.
    Technicians can update status of their own allocations.
    """

    filter_backends = [DjangoFilterBackend, SearchFilter, OrderingFilter]
    filterset_fields = ["status", "priority", "department", "assigned_to"]
    search_fields = ["test_order__order_id", "sample__sample_id"]
    ordering_fields = ["created_at", "priority", "status"]
    ordering = ["-created_at"]

    def get_permissions(self):
        if self.action in ["assign", "destroy"]:
            return [IsAuthenticated(), IsLabAdmin()]
        if self.action in ["start", "complete"]:
            return [IsAuthenticated(), IsLabTechnician()]
        return [IsAuthenticated(), IsLabStaff()]

    def get_serializer_class(self):
        if self.action == "list":
            return TestAllocationListSerializer
        if self.action == "assign":
            return AssignTechnicianSerializer
        return TestAllocationSerializer

    def get_queryset(self):
        user = self.request.user

        qs = TestAllocation.objects.select_related(
            "laboratory",
            "test_order",
            "test_order_item",
            "sample",
            "assigned_to",
            "assigned_by",
            "department",
        )

        if user.has_role(Role.SUPER_ADMIN):
            return qs

        # Technicians only see their own queue
        if user.has_role(Role.LAB_TECHNICIAN) and not user.has_any_role([Role.LAB_ADMIN, Role.PATHOLOGIST]):
            return qs.filter(assigned_to=user)

        lab_ids = list(user.laboratory_memberships.filter(is_active=True).values_list("laboratory_id", flat=True))
        return qs.filter(laboratory__in=lab_ids)

    # ------------------------------------------------------------------ #
    #  Custom actions                                                       #
    # ------------------------------------------------------------------ #

    @action(detail=True, methods=["post"], permission_classes=[IsAuthenticated, IsLabAdmin])
    def assign(self, request, pk=None):
        """Assign or reassign a technician to this allocation."""
        allocation = self.get_object()

        serializer = AssignTechnicianSerializer(data=request.data)
        if not serializer.is_valid():
            return Response(
                {"success": False, "detail": serializer.errors},
                status=status.HTTP_400_BAD_REQUEST,
            )

        from apps.accounts.models import User

        try:
            technician = User.objects.get(id=serializer.validated_data["user_id"])
        except User.DoesNotExist:
            return Response(
                {"success": False, "detail": "User not found."},
                status=status.HTTP_404_NOT_FOUND,
            )

        if allocation.status == TestAllocation.STATUS_COMPLETED:
            return Response(
                {"success": False, "detail": "Cannot reassign a completed allocation."},
                status=status.HTTP_400_BAD_REQUEST,
            )

        allocation.assigned_to = technician
        allocation.assigned_by = request.user
        allocation.assigned_at = timezone.now()
        allocation.status = TestAllocation.STATUS_ASSIGNED
        if serializer.validated_data.get("notes"):
            allocation.notes = serializer.validated_data["notes"]
        allocation.save()

        return Response(
            {"success": True, "data": TestAllocationSerializer(allocation).data},
            status=status.HTTP_200_OK,
        )

    @action(detail=True, methods=["post"], permission_classes=[IsAuthenticated, IsLabTechnician])
    def start(self, request, pk=None):
        """Technician starts working on this allocation."""
        allocation = self.get_object()

        if allocation.status != TestAllocation.STATUS_ASSIGNED:
            return Response(
                {"success": False, "detail": "Only assigned allocations can be started."},
                status=status.HTTP_400_BAD_REQUEST,
            )

        # Technicians can only start their own allocations (unless admin)
        user = request.user
        if not user.has_any_role([Role.LAB_ADMIN, Role.SUPER_ADMIN]):
            if allocation.assigned_to_id != user.id:
                return Response(
                    {"success": False, "detail": "You can only start allocations assigned to you."},
                    status=status.HTTP_403_FORBIDDEN,
                )

        allocation.status = TestAllocation.STATUS_IN_PROGRESS
        allocation.started_at = timezone.now()
        allocation.save()

        return Response(
            {"success": True, "data": TestAllocationSerializer(allocation).data},
            status=status.HTTP_200_OK,
        )

    @action(detail=True, methods=["post"], permission_classes=[IsAuthenticated, IsLabTechnician])
    def complete(self, request, pk=None):
        """Mark this allocation as completed after result entry."""
        allocation = self.get_object()

        if allocation.status != TestAllocation.STATUS_IN_PROGRESS:
            return Response(
                {"success": False, "detail": "Only in-progress allocations can be completed."},
                status=status.HTTP_400_BAD_REQUEST,
            )

        allocation.status = TestAllocation.STATUS_COMPLETED
        allocation.completed_at = timezone.now()
        allocation.save()

        return Response(
            {"success": True, "data": TestAllocationSerializer(allocation).data},
            status=status.HTTP_200_OK,
        )

    @action(detail=False, methods=["get"], permission_classes=[IsAuthenticated, IsLabTechnician])
    def my_queue(self, request):
        """Return the current technician's pending and in-progress allocations."""
        qs = (
            TestAllocation.objects.filter(
                assigned_to=request.user,
                status__in=[TestAllocation.STATUS_ASSIGNED, TestAllocation.STATUS_IN_PROGRESS],
            )
            .select_related(
                "laboratory",
                "test_order",
                "test_order_item",
                "sample",
            )
            .order_by("priority", "created_at")
        )

        serializer = TestAllocationListSerializer(qs, many=True)
        return Response({"success": True, "data": serializer.data}, status=status.HTTP_200_OK)
