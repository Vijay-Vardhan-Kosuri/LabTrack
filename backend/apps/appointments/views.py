"""
LabTrack Appointments Views
"""
import logging
from django.utils import timezone
from rest_framework import viewsets, status
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
from django_filters.rest_framework import DjangoFilterBackend
from rest_framework.filters import SearchFilter, OrderingFilter
import django_filters

from .models import Appointment
from .serializers import (
    AppointmentSerializer,
    AppointmentListSerializer,
    AppointmentCreateSerializer,
)
from apps.core.permissions import IsReceptionist, IsLabStaff
from apps.accounts.constants import Role

logger = logging.getLogger("apps.appointments")


class AppointmentFilter(django_filters.FilterSet):
    date_from = django_filters.DateFilter(field_name="scheduled_date", lookup_expr="gte")
    date_to = django_filters.DateFilter(field_name="scheduled_date", lookup_expr="lte")

    class Meta:
        model = Appointment
        fields = ["status", "appointment_type", "patient", "laboratory"]


class AppointmentViewSet(viewsets.ModelViewSet):
    """CRUD and lifecycle actions for patient appointments."""

    filter_backends = [DjangoFilterBackend, SearchFilter, OrderingFilter]
    filterset_class = AppointmentFilter
    search_fields = [
        "appointment_number", "patient__first_name", "patient__last_name",
    ]
    ordering_fields = ["scheduled_date", "scheduled_time", "created_at"]
    ordering = ["scheduled_date", "scheduled_time"]

    def get_permissions(self):
        if self.action in ["create", "update", "partial_update", "confirm",
                            "check_in", "complete", "cancel"]:
            return [IsAuthenticated(), IsReceptionist()]
        if self.action == "destroy":
            return [IsAuthenticated(), IsReceptionist()]
        return [IsAuthenticated(), IsLabStaff()]

    def get_serializer_class(self):
        if self.action == "list":
            return AppointmentListSerializer
        if self.action == "create":
            return AppointmentCreateSerializer
        return AppointmentSerializer

    def get_queryset(self):
        user = self.request.user
        qs = Appointment.objects.select_related(
            "laboratory", "patient", "created_by", "cancelled_by"
        )
        if user.has_role(Role.SUPER_ADMIN):
            return qs
        lab_ids = list(
            user.laboratory_memberships.filter(is_active=True).values_list("laboratory_id", flat=True)
        )
        return qs.filter(laboratory__in=lab_ids)

    def perform_create(self, serializer):
        serializer.save(
            created_by=self.request.user,
            appointment_number=Appointment.generate_appointment_number(),
        )

    # ------------------------------------------------------------------ #
    #  Lifecycle actions                                                    #
    # ------------------------------------------------------------------ #

    @action(detail=True, methods=["post"], permission_classes=[IsAuthenticated, IsReceptionist])
    def confirm(self, request, pk=None):
        """Confirm a scheduled appointment."""
        appt = self.get_object()
        if appt.status != Appointment.STATUS_SCHEDULED:
            return Response(
                {"success": False, "detail": "Only scheduled appointments can be confirmed."},
                status=status.HTTP_400_BAD_REQUEST,
            )
        appt.status = Appointment.STATUS_CONFIRMED
        appt.save(update_fields=["status"])
        return Response(
            {"success": True, "data": AppointmentSerializer(appt).data}, status=status.HTTP_200_OK
        )

    @action(detail=True, methods=["post"], permission_classes=[IsAuthenticated, IsReceptionist])
    def check_in(self, request, pk=None):
        """Mark a patient as checked in."""
        appt = self.get_object()
        if appt.status not in (Appointment.STATUS_SCHEDULED, Appointment.STATUS_CONFIRMED):
            return Response(
                {"success": False, "detail": "Only scheduled or confirmed appointments can be checked in."},
                status=status.HTTP_400_BAD_REQUEST,
            )
        appt.status = Appointment.STATUS_CHECKED_IN
        appt.save(update_fields=["status"])
        return Response(
            {"success": True, "data": AppointmentSerializer(appt).data}, status=status.HTTP_200_OK
        )

    @action(detail=True, methods=["post"], permission_classes=[IsAuthenticated, IsReceptionist])
    def complete(self, request, pk=None):
        """Mark an appointment as completed."""
        appt = self.get_object()
        if appt.status != Appointment.STATUS_CHECKED_IN:
            return Response(
                {"success": False, "detail": "Only checked-in appointments can be completed."},
                status=status.HTTP_400_BAD_REQUEST,
            )
        appt.status = Appointment.STATUS_COMPLETED
        appt.save(update_fields=["status"])
        return Response(
            {"success": True, "data": AppointmentSerializer(appt).data}, status=status.HTTP_200_OK
        )

    @action(detail=True, methods=["post"], permission_classes=[IsAuthenticated, IsReceptionist])
    def cancel(self, request, pk=None):
        """Cancel an appointment."""
        appt = self.get_object()
        if appt.status in (Appointment.STATUS_COMPLETED, Appointment.STATUS_CANCELLED):
            return Response(
                {"success": False, "detail": "This appointment cannot be cancelled."},
                status=status.HTTP_400_BAD_REQUEST,
            )
        cancel_reason = request.data.get("cancel_reason", "")
        appt.status = Appointment.STATUS_CANCELLED
        appt.cancelled_by = request.user
        appt.cancelled_at = timezone.now()
        appt.cancel_reason = cancel_reason
        appt.save(update_fields=["status", "cancelled_by", "cancelled_at", "cancel_reason"])
        return Response(
            {"success": True, "data": AppointmentSerializer(appt).data}, status=status.HTTP_200_OK
        )
