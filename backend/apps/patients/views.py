"""
LabTrack Patient Views
"""

import logging

from django.db.models import Q

import django_filters
from django_filters.rest_framework import DjangoFilterBackend
from rest_framework import status, viewsets
from rest_framework.decorators import action
from rest_framework.filters import OrderingFilter, SearchFilter
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response

from apps.audit.mixins import AuditMixin
from apps.core.permissions import IsLabAdmin, IsReceptionist

from .models import Doctor, Patient, PatientMedicalInformation
from .serializers import (
    DoctorSerializer,
    DuplicatePatientCheckSerializer,
    PatientDetailSerializer,
    PatientListSerializer,
    PatientMedicalInfoSerializer,
    PatientSerializer,
)

logger = logging.getLogger("apps.patients")


class PatientFilter(django_filters.FilterSet):
    name = django_filters.CharFilter(method="filter_name")
    registered_after = django_filters.DateFilter(field_name="created_at", lookup_expr="date__gte")
    registered_before = django_filters.DateFilter(field_name="created_at", lookup_expr="date__lte")

    class Meta:
        model = Patient
        fields = ["is_active", "gender", "blood_group", "laboratory"]

    def filter_name(self, queryset, name, value):
        return queryset.filter(Q(first_name__icontains=value) | Q(last_name__icontains=value))


class PatientViewSet(AuditMixin, viewsets.ModelViewSet):
    """
    Patient management endpoints.
    - List/search patients: Receptionist+
    - Create patient: Receptionist+
    - View detail: Receptionist+, or the patient themselves
    - Update: Receptionist+
    - Delete (soft): Lab Admin+
    """

    filter_backends = [DjangoFilterBackend, SearchFilter, OrderingFilter]
    filterset_class = PatientFilter
    search_fields = ["patient_id", "first_name", "last_name", "phone", "email"]
    ordering_fields = ["first_name", "last_name", "created_at", "patient_id"]
    ordering = ["-created_at"]

    def get_permissions(self):
        if self.action in ["destroy"]:
            return [IsAuthenticated(), IsLabAdmin()]
        if self.action in ["list", "retrieve", "medical_info"]:
            return [IsAuthenticated(), IsReceptionist()]
        return [IsAuthenticated(), IsReceptionist()]

    def get_serializer_class(self):
        if self.action == "list":
            return PatientListSerializer
        if self.action == "retrieve":
            return PatientDetailSerializer
        return PatientSerializer

    def get_queryset(self):
        user = self.request.user
        from apps.accounts.constants import Role

        if user.has_role(Role.SUPER_ADMIN):
            return Patient.objects.all().select_related("laboratory", "registered_by")
        if user.has_role(Role.PATIENT):
            # Patients can only see their own record
            return Patient.objects.filter(user=user)
        # Staff see patients of their laboratory
        lab_ids = user.laboratory_memberships.filter(is_active=True).values_list("laboratory_id", flat=True)
        return Patient.objects.filter(laboratory__in=lab_ids).select_related("laboratory", "registered_by")

    def perform_destroy(self, instance):
        """Soft-deactivate rather than hard-delete."""
        instance.is_active = False
        instance.save(update_fields=["is_active"])

    @action(detail=True, methods=["get", "put", "patch"], permission_classes=[IsAuthenticated, IsReceptionist])
    def medical_info(self, request, pk=None):
        patient = self.get_object()
        if request.method == "GET":
            try:
                info = patient.medical_info
            except PatientMedicalInformation.DoesNotExist:
                return Response({"success": True, "data": None})
            serializer = PatientMedicalInfoSerializer(info)
            return Response({"success": True, "data": serializer.data})

        # PUT or PATCH
        try:
            info = patient.medical_info
        except PatientMedicalInformation.DoesNotExist:
            info = None

        partial = request.method == "PATCH"
        serializer = PatientMedicalInfoSerializer(info, data=request.data, partial=partial)
        if serializer.is_valid():
            if info:
                instance = serializer.save(last_updated_by=request.user)
            else:
                instance = serializer.save(patient=patient, last_updated_by=request.user)
            return Response({"success": True, "data": PatientMedicalInfoSerializer(instance).data})
        return Response({"success": False, "detail": serializer.errors}, status=status.HTTP_400_BAD_REQUEST)

    @action(detail=False, methods=["post"], permission_classes=[IsAuthenticated, IsReceptionist])
    def check_duplicate(self, request):
        """Check for potential duplicate patient records before registration."""
        serializer = DuplicatePatientCheckSerializer(data=request.data)
        if not serializer.is_valid():
            return Response({"success": False, "detail": serializer.errors}, status=status.HTTP_400_BAD_REQUEST)

        data = serializer.validated_data
        duplicates = Patient.objects.filter(
            laboratory_id=data["laboratory_id"],
            first_name__iexact=data["first_name"],
            last_name__iexact=data["last_name"],
            date_of_birth=data["date_of_birth"],
        )
        if data.get("phone"):
            phone_match = Patient.objects.filter(
                laboratory_id=data["laboratory_id"],
                phone=data["phone"],
            )
            duplicates = duplicates | phone_match

        duplicate_data = PatientListSerializer(duplicates.distinct(), many=True).data
        return Response(
            {
                "success": True,
                "data": {
                    "has_duplicates": duplicates.exists(),
                    "duplicates": duplicate_data,
                },
            }
        )

    @action(detail=True, methods=["get"], permission_classes=[IsAuthenticated, IsReceptionist])
    def test_history(self, request, pk=None):
        """Return all test orders for this patient."""
        patient = self.get_object()
        from apps.test_catalog.models import TestOrder

        orders = TestOrder.objects.filter(patient=patient).order_by("-created_at")
        from apps.test_catalog.serializers import TestOrderListSerializer

        serializer = TestOrderListSerializer(orders, many=True)
        return Response({"success": True, "data": serializer.data})


class DoctorViewSet(viewsets.ModelViewSet):
    """Managing referring doctors."""

    serializer_class = DoctorSerializer
    permission_classes = [IsAuthenticated, IsReceptionist]
    filter_backends = [DjangoFilterBackend, SearchFilter, OrderingFilter]
    filterset_fields = ["laboratory", "is_active"]
    search_fields = ["name", "specialization", "registration_number"]
    ordering_fields = ["name"]

    def get_queryset(self):
        user = self.request.user
        from apps.accounts.constants import Role

        if user.has_role(Role.SUPER_ADMIN):
            return Doctor.objects.all()
        lab_ids = user.laboratory_memberships.filter(is_active=True).values_list("laboratory_id", flat=True)
        return Doctor.objects.filter(laboratory__in=lab_ids)
