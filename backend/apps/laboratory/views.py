"""
LabTrack Laboratory Views
"""

from django_filters.rest_framework import DjangoFilterBackend
from rest_framework import status, viewsets
from rest_framework.decorators import action
from rest_framework.filters import OrderingFilter, SearchFilter
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response

from apps.core.permissions import IsLabAdmin, IsSuperAdmin

from .models import Department, Laboratory, LaboratorySettings
from .serializers import (
    DepartmentSerializer,
    LaboratoryListSerializer,
    LaboratorySerializer,
    LaboratorySettingsSerializer,
)


class LaboratoryViewSet(viewsets.ModelViewSet):
    """CRUD for laboratories. Super Admin only for create/update/delete."""

    queryset = Laboratory.objects.all().order_by("name")
    filter_backends = [DjangoFilterBackend, SearchFilter, OrderingFilter]
    filterset_fields = ["is_active", "city", "state"]
    search_fields = ["name", "code", "city"]
    ordering_fields = ["name", "created_at"]

    def get_permissions(self):
        if self.action in ["list", "retrieve"]:
            return [IsAuthenticated(), IsLabAdmin()]
        return [IsAuthenticated(), IsSuperAdmin()]

    def get_serializer_class(self):
        if self.action == "list":
            return LaboratoryListSerializer
        return LaboratorySerializer

    @action(
        detail=True,
        methods=["get", "post", "put"],
        url_path="settings",
        permission_classes=[IsAuthenticated, IsLabAdmin],
    )
    def lab_settings(self, request, pk=None):
        lab = self.get_object()
        if request.method == "GET":
            qs = LaboratorySettings.objects.filter(laboratory=lab)
            serializer = LaboratorySettingsSerializer(qs, many=True)
            return Response({"success": True, "data": serializer.data})
        serializer = LaboratorySettingsSerializer(data=request.data)
        if serializer.is_valid():
            LaboratorySettings.objects.update_or_create(
                laboratory=lab,
                key=serializer.validated_data["key"],
                defaults={
                    "value": serializer.validated_data["value"],
                    "description": serializer.validated_data.get("description", ""),
                },
            )
            return Response({"success": True, "message": "Setting saved."})
        return Response({"success": False, "detail": serializer.errors}, status=status.HTTP_400_BAD_REQUEST)

    @action(detail=True, methods=["get"], permission_classes=[IsAuthenticated, IsLabAdmin])
    def departments(self, request, pk=None):
        lab = self.get_object()
        qs = Department.objects.filter(laboratory=lab, is_active=True)
        serializer = DepartmentSerializer(qs, many=True)
        return Response({"success": True, "data": serializer.data})


class DepartmentViewSet(viewsets.ModelViewSet):
    queryset = Department.objects.all()
    serializer_class = DepartmentSerializer
    permission_classes = [IsAuthenticated, IsLabAdmin]
    filter_backends = [DjangoFilterBackend, SearchFilter]
    filterset_fields = ["laboratory", "is_active"]
    search_fields = ["name", "code"]
