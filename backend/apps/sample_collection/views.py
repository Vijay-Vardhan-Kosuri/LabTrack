"""
LabTrack Sample Collection Views
"""
import uuid
import logging
from django.utils import timezone
from rest_framework import viewsets, status
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
from django_filters.rest_framework import DjangoFilterBackend
from rest_framework.filters import SearchFilter, OrderingFilter

from .models import Sample, SampleRejection, SampleLabel
from .serializers import (
    SampleSerializer,
    SampleListSerializer,
    SampleCollectionSerializer,
    SampleRejectionSerializer,
    SampleLabelSerializer,
)
from apps.core.permissions import IsPhlebotomist, IsLabStaff, IsLabAdmin
from apps.accounts.constants import Role

logger = logging.getLogger("apps.sample_collection")


def _get_lab_ids(user):
    """Return laboratory IDs that this user belongs to."""
    if user.has_role(Role.SUPER_ADMIN):
        return None  # all labs
    return list(
        user.laboratory_memberships.filter(is_active=True).values_list("laboratory_id", flat=True)
    )


class SampleViewSet(viewsets.ModelViewSet):
    """
    Endpoints for managing specimen lifecycle.

    Retrieve and list samples scoped to the current user's laboratory.
    Phlebotomists can record collection; lab staff can receive and accept.
    """

    filter_backends = [DjangoFilterBackend, SearchFilter, OrderingFilter]
    filterset_fields = ["status", "priority", "sample_type", "collection_location"]
    search_fields = ["sample_id", "barcode", "patient__first_name", "patient__last_name"]
    ordering_fields = ["created_at", "collected_at", "priority", "status"]
    ordering = ["-created_at"]

    def get_permissions(self):
        if self.action in ["collect"]:
            return [IsAuthenticated(), IsPhlebotomist()]
        if self.action in ["destroy"]:
            return [IsAuthenticated(), IsLabAdmin()]
        return [IsAuthenticated(), IsLabStaff()]

    def get_serializer_class(self):
        if self.action == "list":
            return SampleListSerializer
        if self.action == "collect":
            return SampleCollectionSerializer
        if self.action == "reject":
            return SampleRejectionSerializer
        if self.action == "generate_label":
            return SampleLabelSerializer
        return SampleSerializer

    def get_queryset(self):
        user = self.request.user
        lab_ids = _get_lab_ids(user)
        qs = Sample.objects.select_related(
            "laboratory", "patient", "test_order", "collected_by", "received_by", "accepted_by"
        )
        if lab_ids is None:
            return qs
        return qs.filter(laboratory__in=lab_ids)

    # ------------------------------------------------------------------ #
    #  Custom actions                                                       #
    # ------------------------------------------------------------------ #

    @action(detail=True, methods=["post"], permission_classes=[IsAuthenticated, IsPhlebotomist])
    def collect(self, request, pk=None):
        """Record that a phlebotomist has collected the sample."""
        sample = self.get_object()

        if sample.status not in (
            Sample.STATUS_COLLECTION_REQUESTED,
            Sample.STATUS_COLLECTION_ASSIGNED,
        ):
            return Response(
                {"success": False, "detail": f"Cannot collect a sample with status '{sample.status}'."},
                status=status.HTTP_400_BAD_REQUEST,
            )

        serializer = SampleCollectionSerializer(data=request.data)
        if not serializer.is_valid():
            return Response(
                {"success": False, "detail": serializer.errors},
                status=status.HTTP_400_BAD_REQUEST,
            )

        data = serializer.validated_data
        collected_at = data.get("collected_at") or timezone.now()

        # Generate a simple barcode string
        hex_part = uuid.uuid4().hex[:8].upper()
        barcode = f"SMP-{sample.sample_id}-{hex_part}"

        sample.status = Sample.STATUS_COLLECTED
        sample.collected_by = request.user
        sample.collected_at = collected_at
        sample.collection_notes = data.get("collection_notes", "")
        sample.barcode = barcode
        if data.get("volume_ml") is not None:
            sample.volume_ml = data["volume_ml"]
        if data.get("container_type"):
            sample.container_type = data["container_type"]
        sample.save()

        # Create tracking event
        _create_tracking_event(
            sample=sample,
            event_type="collected",
            from_status=Sample.STATUS_COLLECTION_REQUESTED,
            to_status=Sample.STATUS_COLLECTED,
            performed_by=request.user,
            notes=data.get("collection_notes", ""),
        )

        return Response(
            {"success": True, "data": SampleSerializer(sample).data},
            status=status.HTTP_200_OK,
        )

    @action(detail=True, methods=["post"], permission_classes=[IsAuthenticated, IsLabStaff])
    def receive(self, request, pk=None):
        """Lab technician receives the collected sample at the lab."""
        sample = self.get_object()

        if sample.status != Sample.STATUS_COLLECTED:
            return Response(
                {"success": False, "detail": f"Cannot receive a sample with status '{sample.status}'."},
                status=status.HTTP_400_BAD_REQUEST,
            )

        notes = request.data.get("notes", "")
        sample.status = Sample.STATUS_RECEIVED
        sample.received_by = request.user
        sample.received_at = timezone.now()
        sample.save()

        _create_tracking_event(
            sample=sample,
            event_type="received",
            from_status=Sample.STATUS_COLLECTED,
            to_status=Sample.STATUS_RECEIVED,
            performed_by=request.user,
            notes=notes,
        )

        return Response(
            {"success": True, "data": SampleSerializer(sample).data},
            status=status.HTTP_200_OK,
        )

    @action(detail=True, methods=["post"], permission_classes=[IsAuthenticated, IsLabStaff])
    def accept(self, request, pk=None):
        """Accept a received sample for processing."""
        sample = self.get_object()

        if sample.status != Sample.STATUS_RECEIVED:
            return Response(
                {"success": False, "detail": f"Cannot accept a sample with status '{sample.status}'."},
                status=status.HTTP_400_BAD_REQUEST,
            )

        notes = request.data.get("notes", "")
        sample.status = Sample.STATUS_ACCEPTED
        sample.accepted_by = request.user
        sample.accepted_at = timezone.now()
        sample.save()

        _create_tracking_event(
            sample=sample,
            event_type="accepted",
            from_status=Sample.STATUS_RECEIVED,
            to_status=Sample.STATUS_ACCEPTED,
            performed_by=request.user,
            notes=notes,
        )

        return Response(
            {"success": True, "data": SampleSerializer(sample).data},
            status=status.HTTP_200_OK,
        )

    @action(detail=True, methods=["post"], permission_classes=[IsAuthenticated, IsLabStaff])
    def reject(self, request, pk=None):
        """Reject a sample and record the rejection reason."""
        sample = self.get_object()

        if sample.status not in (Sample.STATUS_RECEIVED, Sample.STATUS_ACCEPTED):
            return Response(
                {"success": False, "detail": f"Cannot reject a sample with status '{sample.status}'."},
                status=status.HTTP_400_BAD_REQUEST,
            )

        rejection_reason = request.data.get("rejection_reason")
        if not rejection_reason:
            return Response(
                {"success": False, "detail": "rejection_reason is required."},
                status=status.HTTP_400_BAD_REQUEST,
            )

        rejection_notes = request.data.get("rejection_notes", "")
        recollection_required = request.data.get("recollection_required", True)

        prev_status = sample.status
        sample.status = Sample.STATUS_REJECTED
        sample.save()

        rejection = SampleRejection.objects.create(
            sample=sample,
            rejected_by=request.user,
            rejection_reason=rejection_reason,
            rejection_notes=rejection_notes,
            recollection_required=recollection_required,
            rejected_at=timezone.now(),
        )

        _create_tracking_event(
            sample=sample,
            event_type="rejected",
            from_status=prev_status,
            to_status=Sample.STATUS_REJECTED,
            performed_by=request.user,
            notes=rejection_notes,
            metadata={"rejection_reason": rejection_reason},
        )

        return Response(
            {"success": True, "data": SampleRejectionSerializer(rejection).data},
            status=status.HTTP_200_OK,
        )

    @action(detail=True, methods=["post"], permission_classes=[IsAuthenticated, IsLabStaff])
    def generate_label(self, request, pk=None):
        """Generate or regenerate the label data for a sample."""
        sample = self.get_object()

        label_data = {
            "sample_id": sample.sample_id,
            "patient_name": sample.patient.full_name,
            "sample_type": sample.get_sample_type_display(),
            "collected_at": sample.collected_at.isoformat() if sample.collected_at else None,
            "barcode": sample.barcode,
            "priority": sample.priority,
            "laboratory": sample.laboratory.name,
        }

        label, created = SampleLabel.objects.get_or_create(
            sample=sample,
            defaults={"barcode_data": sample.barcode or "", "label_data": label_data},
        )

        if not created:
            label.barcode_data = sample.barcode or ""
            label.label_data = label_data
            label.print_count += 1
            label.printed_at = timezone.now()
            label.printed_by = request.user
            label.save()
        else:
            label.printed_at = timezone.now()
            label.printed_by = request.user
            label.print_count = 1
            label.save()

        event_type = "label_printed" if created else "label_reprinted"
        _create_tracking_event(
            sample=sample,
            event_type=event_type,
            from_status=sample.status,
            to_status=sample.status,
            performed_by=request.user,
        )

        return Response(
            {"success": True, "data": SampleLabelSerializer(label).data},
            status=status.HTTP_200_OK,
        )

    @action(detail=True, methods=["post"], permission_classes=[IsAuthenticated, IsLabStaff])
    def request_recollection(self, request, pk=None):
        """Mark a sample as requiring recollection."""
        sample = self.get_object()

        if sample.status not in (Sample.STATUS_REJECTED, Sample.STATUS_ACCEPTED, Sample.STATUS_RECEIVED):
            return Response(
                {
                    "success": False,
                    "detail": f"Cannot request recollection for a sample with status '{sample.status}'.",
                },
                status=status.HTTP_400_BAD_REQUEST,
            )

        notes = request.data.get("notes", "")
        prev_status = sample.status
        sample.status = Sample.STATUS_RECOLLECTION_REQUIRED
        sample.save()

        _create_tracking_event(
            sample=sample,
            event_type="recollection_required",
            from_status=prev_status,
            to_status=Sample.STATUS_RECOLLECTION_REQUIRED,
            performed_by=request.user,
            notes=notes,
        )

        return Response(
            {"success": True, "data": SampleSerializer(sample).data},
            status=status.HTTP_200_OK,
        )


def _create_tracking_event(sample, event_type, from_status, to_status,
                            performed_by, notes="", location="", metadata=None):
    """Helper: create a SampleTrackingEvent without circular import."""
    try:
        from apps.sample_tracking.models import SampleTrackingEvent
        SampleTrackingEvent.objects.create(
            sample=sample,
            event_type=event_type,
            from_status=from_status,
            to_status=to_status,
            performed_by=performed_by,
            notes=notes,
            location=location,
            metadata=metadata or {},
        )
    except Exception:
        logger.exception("Failed to create tracking event for sample %s", sample.sample_id)
