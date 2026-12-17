"""
LabTrack Audit Views
"""
from rest_framework import viewsets, mixins
from rest_framework.permissions import IsAuthenticated
from django_filters.rest_framework import DjangoFilterBackend
from rest_framework.filters import OrderingFilter
import django_filters

from .models import AuditLog
from .serializers import AuditLogSerializer
from apps.core.permissions import IsSuperAdmin, IsLabAdmin
from apps.accounts.constants import Role


class AuditLogFilter(django_filters.FilterSet):
    date_from = django_filters.DateTimeFilter(field_name="created_at", lookup_expr="gte")
    date_to = django_filters.DateTimeFilter(field_name="created_at", lookup_expr="lte")

    class Meta:
        model = AuditLog
        fields = ["action", "resource_type", "actor", "status", "laboratory"]


class AuditLogViewSet(
    mixins.ListModelMixin,
    mixins.RetrieveModelMixin,
    viewsets.GenericViewSet,
):
    """
    Read-only access to audit logs.
    Super Admins see all logs; Lab Admins see only their own laboratory's logs.
    """

    serializer_class = AuditLogSerializer
    filter_backends = [DjangoFilterBackend, OrderingFilter]
    filterset_class = AuditLogFilter
    ordering_fields = ["created_at", "action", "resource_type"]
    ordering = ["-created_at"]

    def get_permissions(self):
        return [IsAuthenticated(), IsLabAdmin()]

    def get_queryset(self):
        user = self.request.user
        qs = AuditLog.objects.select_related("actor", "laboratory")

        if user.has_role(Role.SUPER_ADMIN):
            return qs

        lab_ids = list(
            user.laboratory_memberships.filter(is_active=True).values_list("laboratory_id", flat=True)
        )
        return qs.filter(laboratory__in=lab_ids)
