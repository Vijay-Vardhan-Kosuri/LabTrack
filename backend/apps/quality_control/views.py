"""
LabTrack Quality Control Views
"""
import logging
from rest_framework import viewsets, status
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
from django_filters.rest_framework import DjangoFilterBackend
from rest_framework.filters import SearchFilter, OrderingFilter

from .models import ControlMaterial, QCRecord, QCRule
from .serializers import ControlMaterialSerializer, QCRecordSerializer, QCRuleSerializer
from apps.core.permissions import IsLabAdmin, IsLabTechnician, IsLabStaff
from apps.accounts.constants import Role

logger = logging.getLogger("apps.quality_control")


def _get_lab_ids(user):
    if user.has_role(Role.SUPER_ADMIN):
        return None
    return list(
        user.laboratory_memberships.filter(is_active=True).values_list("laboratory_id", flat=True)
    )


class ControlMaterialViewSet(viewsets.ModelViewSet):
    """CRUD for QC control materials."""

    serializer_class = ControlMaterialSerializer
    filter_backends = [DjangoFilterBackend, SearchFilter, OrderingFilter]
    filterset_fields = ["level", "is_active"]
    search_fields = ["name", "lot_number", "manufacturer"]
    ordering_fields = ["name", "expiry_date"]
    ordering = ["name"]

    def get_permissions(self):
        if self.action in ["create", "update", "partial_update", "destroy"]:
            return [IsAuthenticated(), IsLabAdmin()]
        return [IsAuthenticated(), IsLabStaff()]

    def get_queryset(self):
        lab_ids = _get_lab_ids(self.request.user)
        qs = ControlMaterial.objects.select_related("laboratory")
        if lab_ids is None:
            return qs
        return qs.filter(laboratory__in=lab_ids)


class QCRecordViewSet(viewsets.ModelViewSet):
    """CRUD and review actions for QC records."""

    serializer_class = QCRecordSerializer
    filter_backends = [DjangoFilterBackend, SearchFilter, OrderingFilter]
    filterset_fields = ["status", "passed", "test", "equipment", "control_material"]
    search_fields = ["notes"]
    ordering_fields = ["performed_at", "status"]
    ordering = ["-performed_at"]

    def get_permissions(self):
        if self.action in ["create"]:
            return [IsAuthenticated(), IsLabTechnician()]
        if self.action in ["review", "update", "partial_update", "destroy"]:
            return [IsAuthenticated(), IsLabAdmin()]
        return [IsAuthenticated(), IsLabStaff()]

    def get_queryset(self):
        lab_ids = _get_lab_ids(self.request.user)
        qs = QCRecord.objects.select_related(
            "laboratory", "test", "equipment", "control_material", "performed_by"
        )
        if lab_ids is None:
            return qs
        return qs.filter(laboratory__in=lab_ids)

    def perform_create(self, serializer):
        serializer.save(performed_by=self.request.user)

    @action(detail=True, methods=["post"], permission_classes=[IsAuthenticated, IsLabAdmin])
    def review(self, request, pk=None):
        """Lab admin reviews a pending QC record and updates its status."""
        record = self.get_object()

        if record.status != QCRecord.STATUS_PENDING_REVIEW:
            return Response(
                {"success": False, "detail": "Only pending QC records can be reviewed."},
                status=status.HTTP_400_BAD_REQUEST,
            )

        new_status = request.data.get("status")
        corrective_action = request.data.get("corrective_action", "")

        valid_statuses = [QCRecord.STATUS_PASSED, QCRecord.STATUS_FAILED, QCRecord.STATUS_INVALIDATED]
        if new_status not in valid_statuses:
            return Response(
                {"success": False, "detail": f"status must be one of: {valid_statuses}."},
                status=status.HTTP_400_BAD_REQUEST,
            )

        record.status = new_status
        if corrective_action:
            record.corrective_action = corrective_action
        record.save(update_fields=["status", "corrective_action"])

        return Response(
            {"success": True, "data": QCRecordSerializer(record).data},
            status=status.HTTP_200_OK,
        )


class QCRuleViewSet(viewsets.ModelViewSet):
    """CRUD for QC rules."""

    serializer_class = QCRuleSerializer
    filter_backends = [DjangoFilterBackend, OrderingFilter]
    filterset_fields = ["test", "is_active", "rule_type"]
    ordering_fields = ["name"]
    ordering = ["test", "name"]

    def get_permissions(self):
        if self.action in ["create", "update", "partial_update", "destroy"]:
            return [IsAuthenticated(), IsLabAdmin()]
        return [IsAuthenticated(), IsLabStaff()]

    def get_queryset(self):
        lab_ids = _get_lab_ids(self.request.user)
        qs = QCRule.objects.select_related("laboratory", "test")
        if lab_ids is None:
            return qs
        return qs.filter(laboratory__in=lab_ids)
