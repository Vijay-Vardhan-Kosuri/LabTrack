"""
LabTrack Test Catalog and Test Order Views
"""
import logging
from django.utils import timezone
from rest_framework import viewsets, status
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
from django_filters.rest_framework import DjangoFilterBackend
from rest_framework.filters import SearchFilter, OrderingFilter

from .models import (
    TestCategory, DiagnosticTest, ReferenceRange, TestPackage,
    TestPackageItem, TestOrder, TestOrderItem
)
from .serializers import (
    TestCategorySerializer, DiagnosticTestSerializer, DiagnosticTestListSerializer,
    ReferenceRangeSerializer, TestPackageSerializer,
    TestOrderCreateSerializer, TestOrderSerializer, TestOrderListSerializer
)
from apps.core.permissions import IsReceptionist, IsLabAdmin, IsSuperAdmin, IsLabStaff

logger = logging.getLogger("apps.test_catalog")


class TestCategoryViewSet(viewsets.ModelViewSet):
    serializer_class = TestCategorySerializer
    filter_backends = [DjangoFilterBackend, SearchFilter, OrderingFilter]
    filterset_fields = ["laboratory", "is_active", "category_type"]
    search_fields = ["name", "code"]
    ordering_fields = ["name", "display_order"]

    def get_permissions(self):
        if self.action in ["list", "retrieve"]:
            return [IsAuthenticated(), IsLabStaff()]
        return [IsAuthenticated(), IsLabAdmin()]

    def get_queryset(self):
        user = self.request.user
        from apps.accounts.constants import Role
        if user.has_role(Role.SUPER_ADMIN):
            return TestCategory.objects.all()
        lab_ids = user.laboratory_memberships.filter(is_active=True).values_list("laboratory_id", flat=True)
        return TestCategory.objects.filter(laboratory__in=lab_ids)


class DiagnosticTestViewSet(viewsets.ModelViewSet):
    filter_backends = [DjangoFilterBackend, SearchFilter, OrderingFilter]
    filterset_fields = ["laboratory", "category", "sample_type", "is_active"]
    search_fields = ["name", "code", "description"]
    ordering_fields = ["name", "code", "price"]

    def get_permissions(self):
        if self.action in ["list", "retrieve"]:
            return [IsAuthenticated(), IsLabStaff()]
        return [IsAuthenticated(), IsLabAdmin()]

    def get_serializer_class(self):
        if self.action == "list":
            return DiagnosticTestListSerializer
        return DiagnosticTestSerializer

    def get_queryset(self):
        user = self.request.user
        from apps.accounts.constants import Role
        if user.has_role(Role.SUPER_ADMIN):
            return DiagnosticTest.objects.all().select_related("category", "laboratory")
        lab_ids = user.laboratory_memberships.filter(is_active=True).values_list("laboratory_id", flat=True)
        return DiagnosticTest.objects.filter(laboratory__in=lab_ids).select_related("category", "laboratory")

    @action(detail=True, methods=["get", "post"], permission_classes=[IsAuthenticated, IsLabAdmin])
    def reference_ranges(self, request, pk=None):
        test = self.get_object()
        if request.method == "GET":
            ranges = ReferenceRange.objects.filter(test=test, is_active=True)
            return Response({"success": True, "data": ReferenceRangeSerializer(ranges, many=True).data})
        serializer = ReferenceRangeSerializer(data=request.data)
        if serializer.is_valid():
            serializer.save(test=test)
            return Response({"success": True, "data": serializer.data}, status=status.HTTP_201_CREATED)
        return Response({"success": False, "detail": serializer.errors}, status=status.HTTP_400_BAD_REQUEST)


class TestPackageViewSet(viewsets.ModelViewSet):
    serializer_class = TestPackageSerializer
    filter_backends = [DjangoFilterBackend, SearchFilter]
    filterset_fields = ["laboratory", "is_active"]
    search_fields = ["name", "code"]

    def get_permissions(self):
        if self.action in ["list", "retrieve"]:
            return [IsAuthenticated(), IsLabStaff()]
        return [IsAuthenticated(), IsLabAdmin()]

    def get_queryset(self):
        user = self.request.user
        from apps.accounts.constants import Role
        if user.has_role(Role.SUPER_ADMIN):
            return TestPackage.objects.all().prefetch_related("package_items__test")
        lab_ids = user.laboratory_memberships.filter(is_active=True).values_list("laboratory_id", flat=True)
        return TestPackage.objects.filter(laboratory__in=lab_ids).prefetch_related("package_items__test")


class TestOrderViewSet(viewsets.ModelViewSet):
    filter_backends = [DjangoFilterBackend, SearchFilter, OrderingFilter]
    filterset_fields = ["laboratory", "status", "priority", "patient"]
    search_fields = ["order_id", "patient__first_name", "patient__last_name", "patient__patient_id"]
    ordering_fields = ["created_at", "priority", "status"]
    ordering = ["-created_at"]

    def get_permissions(self):
        if self.action in ["create"]:
            return [IsAuthenticated(), IsReceptionist()]
        if self.action in ["list", "retrieve"]:
            return [IsAuthenticated(), IsLabStaff()]
        if self.action in ["cancel"]:
            return [IsAuthenticated(), IsReceptionist()]
        return [IsAuthenticated(), IsLabAdmin()]

    def get_serializer_class(self):
        if self.action == "create":
            return TestOrderCreateSerializer
        if self.action == "list":
            return TestOrderListSerializer
        return TestOrderSerializer

    def get_queryset(self):
        user = self.request.user
        from apps.accounts.constants import Role
        if user.has_role(Role.SUPER_ADMIN):
            return TestOrder.objects.all().select_related("patient", "referring_doctor", "laboratory")
        if user.has_role(Role.PATIENT):
            try:
                patient = user.patient_profile
                return TestOrder.objects.filter(patient=patient).select_related("patient", "laboratory")
            except Exception:
                return TestOrder.objects.none()
        lab_ids = user.laboratory_memberships.filter(is_active=True).values_list("laboratory_id", flat=True)
        return TestOrder.objects.filter(laboratory__in=lab_ids).select_related(
            "patient", "referring_doctor", "laboratory"
        )

    @action(detail=True, methods=["post"], permission_classes=[IsAuthenticated, IsReceptionist])
    def cancel(self, request, pk=None):
        order = self.get_object()
        if order.status in [TestOrder.STATUS_COMPLETED, TestOrder.STATUS_CANCELLED]:
            return Response(
                {"success": False, "detail": f"Cannot cancel an order with status '{order.status}'."},
                status=status.HTTP_400_BAD_REQUEST,
            )
        reason = request.data.get("reason", "")
        if not reason:
            return Response(
                {"success": False, "detail": "A cancellation reason is required."},
                status=status.HTTP_400_BAD_REQUEST,
            )
        order.status = TestOrder.STATUS_CANCELLED
        order.cancel_reason = reason
        order.cancelled_by = request.user
        order.cancelled_at = timezone.now()
        order.save(update_fields=["status", "cancel_reason", "cancelled_by", "cancelled_at"])
        return Response({"success": True, "message": "Order cancelled."})

    @action(detail=True, methods=["post"], permission_classes=[IsAuthenticated, IsReceptionist])
    def confirm(self, request, pk=None):
        order = self.get_object()
        if order.status != TestOrder.STATUS_PENDING:
            return Response(
                {"success": False, "detail": "Only pending orders can be confirmed."},
                status=status.HTTP_400_BAD_REQUEST,
            )
        order.status = TestOrder.STATUS_CONFIRMED
        order.save(update_fields=["status"])
        return Response({"success": True, "message": "Order confirmed."})
