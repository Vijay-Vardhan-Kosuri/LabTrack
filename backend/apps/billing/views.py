"""
LabTrack Billing Views
"""
import uuid
import logging
from decimal import Decimal
from django.utils import timezone
from rest_framework import viewsets, status
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
from django_filters.rest_framework import DjangoFilterBackend
from rest_framework.filters import SearchFilter, OrderingFilter

from .models import Invoice, InvoiceItem, Payment, Refund, TaxConfiguration
from .serializers import (
    InvoiceSerializer, InvoiceListSerializer, PaymentSerializer, RefundSerializer,
    TaxConfigurationSerializer, RecordPaymentSerializer, ApplyDiscountSerializer
)
from apps.core.permissions import IsAccountant, IsLabAdmin, IsSuperAdmin, IsReceptionist
from apps.core.utils import generate_invoice_id

logger = logging.getLogger("apps.billing")


class InvoiceViewSet(viewsets.ModelViewSet):
    filter_backends = [DjangoFilterBackend, SearchFilter, OrderingFilter]
    filterset_fields = ["laboratory", "status", "patient"]
    search_fields = ["invoice_number", "patient__first_name", "patient__last_name", "patient__patient_id"]
    ordering_fields = ["created_at", "total_amount", "status"]
    ordering = ["-created_at"]

    def get_permissions(self):
        if self.action in ["list", "retrieve"]:
            return [IsAuthenticated()]
        if self.action in ["create", "record_payment"]:
            return [IsAuthenticated(), (IsReceptionist | IsAccountant)()]
        if self.action in ["apply_discount"]:
            return [IsAuthenticated(), IsAccountant()]
        return [IsAuthenticated(), IsAccountant()]

    def get_serializer_class(self):
        if self.action == "list":
            return InvoiceListSerializer
        return InvoiceSerializer

    def get_queryset(self):
        user = self.request.user
        from apps.accounts.constants import Role
        if user.has_role(Role.SUPER_ADMIN):
            return Invoice.objects.all().select_related("patient", "laboratory", "test_order")
        if user.has_role(Role.PATIENT):
            try:
                return Invoice.objects.filter(patient=user.patient_profile).select_related("patient")
            except Exception:
                return Invoice.objects.none()
        lab_ids = user.laboratory_memberships.filter(is_active=True).values_list("laboratory_id", flat=True)
        return Invoice.objects.filter(laboratory__in=lab_ids).select_related("patient", "laboratory")

    @action(detail=True, methods=["post"], permission_classes=[IsAuthenticated, IsReceptionist | IsAccountant])
    def record_payment(self, request, pk=None):
        invoice = self.get_object()
        if invoice.status in [Invoice.STATUS_PAID, Invoice.STATUS_CANCELLED]:
            return Response(
                {"success": False, "detail": f"Cannot record payment for invoice with status '{invoice.status}'."},
                status=status.HTTP_400_BAD_REQUEST,
            )
        serializer = RecordPaymentSerializer(data=request.data, context={"invoice": invoice})
        if serializer.is_valid():
            data = serializer.validated_data
            payment = Payment.objects.create(
                invoice=invoice,
                payment_reference=f"PAY-{uuid.uuid4().hex[:10].upper()}",
                amount=data["amount"],
                payment_method=data["payment_method"],
                transaction_id=data.get("transaction_id", ""),
                notes=data.get("notes", ""),
                status=Payment.STATUS_COMPLETED,
                recorded_by=request.user,
            )
            invoice.amount_paid += data["amount"]
            invoice.amount_due = invoice.total_amount - invoice.amount_paid
            if invoice.amount_due <= 0:
                invoice.status = Invoice.STATUS_PAID
            else:
                invoice.status = Invoice.STATUS_PARTIAL
            invoice.save(update_fields=["amount_paid", "amount_due", "status"])
            return Response(
                {"success": True, "data": PaymentSerializer(payment).data},
                status=status.HTTP_201_CREATED,
            )
        return Response({"success": False, "detail": serializer.errors}, status=status.HTTP_400_BAD_REQUEST)

    @action(detail=True, methods=["post"], permission_classes=[IsAuthenticated, IsAccountant])
    def apply_discount(self, request, pk=None):
        invoice = self.get_object()
        if invoice.status not in [Invoice.STATUS_DRAFT, Invoice.STATUS_ISSUED]:
            return Response(
                {"success": False, "detail": "Discount can only be applied to draft or issued invoices."},
                status=status.HTTP_400_BAD_REQUEST,
            )
        serializer = ApplyDiscountSerializer(data=request.data)
        if serializer.is_valid():
            data = serializer.validated_data
            if data["discount_amount"] > invoice.subtotal:
                return Response(
                    {"success": False, "detail": "Discount cannot exceed the subtotal."},
                    status=status.HTTP_400_BAD_REQUEST,
                )
            invoice.discount_amount = data["discount_amount"]
            invoice.discount_reason = data["discount_reason"]
            invoice.discount_authorized_by = request.user
            invoice.total_amount = invoice.subtotal - invoice.discount_amount + invoice.tax_amount
            invoice.amount_due = invoice.total_amount - invoice.amount_paid
            invoice.save(update_fields=["discount_amount", "discount_reason", "discount_authorized_by",
                                        "total_amount", "amount_due"])
            return Response({"success": True, "data": InvoiceSerializer(invoice).data})
        return Response({"success": False, "detail": serializer.errors}, status=status.HTTP_400_BAD_REQUEST)


class PaymentViewSet(viewsets.ReadOnlyModelViewSet):
    serializer_class = PaymentSerializer
    permission_classes = [IsAuthenticated, IsAccountant]
    filter_backends = [DjangoFilterBackend, OrderingFilter]
    filterset_fields = ["invoice", "payment_method", "status"]
    ordering_fields = ["paid_at", "amount"]

    def get_queryset(self):
        user = self.request.user
        from apps.accounts.constants import Role
        if user.has_role(Role.SUPER_ADMIN):
            return Payment.objects.all().select_related("invoice__patient")
        lab_ids = user.laboratory_memberships.filter(is_active=True).values_list("laboratory_id", flat=True)
        return Payment.objects.filter(invoice__laboratory__in=lab_ids).select_related("invoice__patient")


class RefundViewSet(viewsets.ModelViewSet):
    serializer_class = RefundSerializer
    filter_backends = [DjangoFilterBackend, OrderingFilter]
    filterset_fields = ["status"]
    ordering_fields = ["created_at"]

    def get_permissions(self):
        if self.action in ["create"]:
            return [IsAuthenticated(), IsAccountant()]
        if self.action in ["approve", "process", "reject"]:
            return [IsAuthenticated(), IsLabAdmin()]
        return [IsAuthenticated(), IsAccountant()]

    def get_queryset(self):
        user = self.request.user
        from apps.accounts.constants import Role
        if user.has_role(Role.SUPER_ADMIN):
            return Refund.objects.all()
        lab_ids = user.laboratory_memberships.filter(is_active=True).values_list("laboratory_id", flat=True)
        return Refund.objects.filter(payment__invoice__laboratory__in=lab_ids)

    def perform_create(self, serializer):
        serializer.save(
            requested_by=self.request.user,
            refund_reference=f"REF-{uuid.uuid4().hex[:10].upper()}",
        )

    @action(detail=True, methods=["post"], permission_classes=[IsAuthenticated, IsLabAdmin])
    def approve(self, request, pk=None):
        refund = self.get_object()
        if refund.status != Refund.STATUS_PENDING:
            return Response(
                {"success": False, "detail": "Only pending refunds can be approved."},
                status=status.HTTP_400_BAD_REQUEST,
            )
        refund.status = Refund.STATUS_APPROVED
        refund.approved_by = request.user
        refund.save(update_fields=["status", "approved_by"])
        return Response({"success": True, "message": "Refund approved."})
