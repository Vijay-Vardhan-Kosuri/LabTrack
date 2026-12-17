"""
LabTrack Sample Tracking Views
"""
from rest_framework import viewsets, mixins
from rest_framework.permissions import IsAuthenticated
from django_filters.rest_framework import DjangoFilterBackend
from rest_framework.filters import OrderingFilter

from .models import SampleTrackingEvent
from .serializers import SampleTrackingEventSerializer
from apps.core.permissions import IsLabStaff
from apps.accounts.constants import Role


class SampleTrackingEventViewSet(
    mixins.ListModelMixin,
    mixins.RetrieveModelMixin,
    viewsets.GenericViewSet,
):
    """
    Read-only access to sample tracking events.
    Scoped to the current user's laboratory.
    Supports filtering by sample ID via ?sample=<uuid>.
    """

    serializer_class = SampleTrackingEventSerializer
    permission_classes = [IsAuthenticated, IsLabStaff]
    filter_backends = [DjangoFilterBackend, OrderingFilter]
    filterset_fields = ["sample", "event_type"]
    ordering_fields = ["event_at"]
    ordering = ["-event_at"]

    def get_queryset(self):
        user = self.request.user
        qs = SampleTrackingEvent.objects.select_related("sample", "performed_by")

        if user.has_role(Role.SUPER_ADMIN):
            return qs

        lab_ids = list(
            user.laboratory_memberships.filter(is_active=True).values_list("laboratory_id", flat=True)
        )
        return qs.filter(sample__laboratory__in=lab_ids)
