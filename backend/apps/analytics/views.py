"""
LabTrack Analytics Views
Role-scoped dashboard data aggregated via Django ORM.
"""
import logging
from datetime import date, timedelta
from django.utils import timezone
from django.db.models import Sum, Count, Q
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from rest_framework.permissions import IsAuthenticated

from apps.core.permissions import (
    IsSuperAdmin, IsLabAdmin, IsLabTechnician, IsPathologist, IsAccountant
)
from apps.accounts.constants import Role

logger = logging.getLogger("apps.analytics")


def _today_range():
    """Return (start_of_today, end_of_today) as aware datetimes."""
    now = timezone.now()
    start = now.replace(hour=0, minute=0, second=0, microsecond=0)
    end = now.replace(hour=23, minute=59, second=59, microsecond=999999)
    return start, end


def _month_range():
    """Return (start_of_this_month, now) as aware datetimes."""
    now = timezone.now()
    start = now.replace(day=1, hour=0, minute=0, second=0, microsecond=0)
    return start, now


class SuperAdminDashboardView(APIView):
    """High-level platform statistics – Super Admin only."""

    permission_classes = [IsAuthenticated, IsSuperAdmin]

    def get(self, request):
        from apps.laboratory.models import Laboratory
        from apps.accounts.models import User
        from apps.patients.models import Patient
        from apps.test_catalog.models import TestOrder
        from apps.billing.models import Payment

        today_start, today_end = _today_range()
        month_start, month_end = _month_range()

        total_laboratories = Laboratory.objects.filter(is_active=True).count()
        total_users = User.objects.filter(is_active=True).count()
        total_patients = Patient.objects.filter(is_active=True).count()
        total_orders = TestOrder.objects.count()

        revenue_today = (
            Payment.objects.filter(
                status="completed",
                paid_at__range=(today_start, today_end),
            ).aggregate(total=Sum("amount"))["total"]
            or 0
        )

        revenue_this_month = (
            Payment.objects.filter(
                status="completed",
                paid_at__range=(month_start, month_end),
            ).aggregate(total=Sum("amount"))["total"]
            or 0
        )

        from apps.laboratory.serializers import LaboratoryListSerializer
        recent_labs = Laboratory.objects.order_by("-created_at")[:5]
        recent_labs_data = [
            {
                "id": str(lab.id),
                "name": lab.name,
                "code": lab.code,
                "city": lab.city,
                "created_at": lab.created_at.isoformat(),
            }
            for lab in recent_labs
        ]

        return Response(
            {
                "success": True,
                "data": {
                    "total_laboratories": total_laboratories,
                    "total_users": total_users,
                    "total_patients": total_patients,
                    "total_orders": total_orders,
                    "revenue_today": float(revenue_today),
                    "revenue_this_month": float(revenue_this_month),
                    "recent_labs": recent_labs_data,
                },
            },
            status=status.HTTP_200_OK,
        )


class LabDashboardView(APIView):
    """
    Laboratory-level dashboard.
    Accepts ?lab_id= for Super Admins; otherwise uses the requesting user's lab.
    """

    permission_classes = [IsAuthenticated, IsLabAdmin]

    def get(self, request):
        from apps.laboratory.models import Laboratory
        from apps.patients.models import Patient
        from apps.test_catalog.models import TestOrder
        from apps.sample_collection.models import Sample
        from apps.results.models import TestResult
        from apps.billing.models import Payment
        from apps.inventory.models import InventoryItem

        user = request.user
        lab_id = request.query_params.get("lab_id")

        if lab_id:
            if not user.has_role(Role.SUPER_ADMIN):
                return Response(
                    {"success": False, "detail": "You do not have permission to view this lab's data."},
                    status=status.HTTP_403_FORBIDDEN,
                )
            try:
                lab = Laboratory.objects.get(id=lab_id)
            except Laboratory.DoesNotExist:
                return Response(
                    {"success": False, "detail": "Laboratory not found."},
                    status=status.HTTP_404_NOT_FOUND,
                )
        else:
            membership = (
                user.laboratory_memberships.filter(is_active=True)
                .select_related("laboratory")
                .first()
            )
            if not membership:
                return Response(
                    {"success": False, "detail": "No laboratory association found."},
                    status=status.HTTP_400_BAD_REQUEST,
                )
            lab = membership.laboratory

        today_start, today_end = _today_range()

        today_patients = Patient.objects.filter(
            laboratory=lab, created_at__range=(today_start, today_end)
        ).count()

        today_orders = TestOrder.objects.filter(
            laboratory=lab, created_at__range=(today_start, today_end)
        ).count()

        pending_samples = Sample.objects.filter(
            laboratory=lab,
            status__in=[
                Sample.STATUS_COLLECTION_REQUESTED,
                Sample.STATUS_COLLECTION_ASSIGNED,
                Sample.STATUS_COLLECTED,
            ],
        ).count()

        in_progress_tests = TestResult.objects.filter(
            laboratory=lab,
            status__in=[TestResult.STATUS_IN_PROGRESS, TestResult.STATUS_ENTERED],
        ).count()

        completed_reports_today = TestResult.objects.filter(
            laboratory=lab,
            status=TestResult.STATUS_APPROVED,
            approved_at__range=(today_start, today_end),
        ).count()

        revenue_today = (
            Payment.objects.filter(
                invoice__laboratory=lab,
                status="completed",
                paid_at__range=(today_start, today_end),
            ).aggregate(total=Sum("amount"))["total"]
            or 0
        )

        from django.db.models import F
        low_stock_count = InventoryItem.objects.filter(
            laboratory=lab,
            is_active=True,
            current_stock_quantity__lt=F("minimum_stock_level"),
        ).count()

        pending_results = TestResult.objects.filter(
            laboratory=lab,
            status__in=[TestResult.STATUS_SUBMITTED, TestResult.STATUS_UNDER_REVIEW],
        ).count()

        return Response(
            {
                "success": True,
                "data": {
                    "laboratory": {"id": str(lab.id), "name": lab.name, "code": lab.code},
                    "today_patients": today_patients,
                    "today_orders": today_orders,
                    "pending_samples": pending_samples,
                    "in_progress_tests": in_progress_tests,
                    "completed_reports_today": completed_reports_today,
                    "revenue_today": float(revenue_today),
                    "low_stock_count": low_stock_count,
                    "pending_results": pending_results,
                },
            },
            status=status.HTTP_200_OK,
        )


class TechnicianDashboardView(APIView):
    """Workload summary for the requesting technician."""

    permission_classes = [IsAuthenticated, IsLabTechnician]

    def get(self, request):
        from apps.test_allocation.models import TestAllocation
        from django.utils import timezone

        user = request.user
        today_start, today_end = _today_range()

        assigned_pending = TestAllocation.objects.filter(
            assigned_to=user, status=TestAllocation.STATUS_ASSIGNED
        ).count()

        assigned_in_progress = TestAllocation.objects.filter(
            assigned_to=user, status=TestAllocation.STATUS_IN_PROGRESS
        ).count()

        completed_today = TestAllocation.objects.filter(
            assigned_to=user,
            status=TestAllocation.STATUS_COMPLETED,
            completed_at__range=(today_start, today_end),
        ).count()

        # Overdue: assigned more than 24 hours ago but not yet completed
        overdue_cutoff = timezone.now() - timedelta(hours=24)
        overdue_assignments = TestAllocation.objects.filter(
            assigned_to=user,
            status__in=[TestAllocation.STATUS_ASSIGNED, TestAllocation.STATUS_IN_PROGRESS],
            assigned_at__lt=overdue_cutoff,
        ).count()

        return Response(
            {
                "success": True,
                "data": {
                    "assigned_pending": assigned_pending,
                    "assigned_in_progress": assigned_in_progress,
                    "completed_today": completed_today,
                    "overdue_assignments": overdue_assignments,
                },
            },
            status=status.HTTP_200_OK,
        )


class PathologistDashboardView(APIView):
    """Review queue summary for the requesting pathologist."""

    permission_classes = [IsAuthenticated, IsPathologist]

    def get(self, request):
        from apps.results.models import TestResult, ResultReview

        user = request.user
        today_start, today_end = _today_range()

        # Scope to labs the pathologist is a member of
        lab_ids = list(
            user.laboratory_memberships.filter(is_active=True).values_list("laboratory_id", flat=True)
        )

        base_qs = TestResult.objects.filter(laboratory__in=lab_ids)

        pending_review = base_qs.filter(
            status__in=[TestResult.STATUS_SUBMITTED, TestResult.STATUS_UNDER_REVIEW]
        ).count()

        critical_results = base_qs.filter(
            is_critical=True,
            status__in=[
                TestResult.STATUS_SUBMITTED,
                TestResult.STATUS_UNDER_REVIEW,
                TestResult.STATUS_APPROVED,
            ],
        ).count()

        approved_today = ResultReview.objects.filter(
            reviewed_by=user,
            action=ResultReview.ACTION_APPROVED,
            reviewed_at__range=(today_start, today_end),
        ).count()

        rejected_today = ResultReview.objects.filter(
            reviewed_by=user,
            action=ResultReview.ACTION_REJECTED,
            reviewed_at__range=(today_start, today_end),
        ).count()

        return Response(
            {
                "success": True,
                "data": {
                    "pending_review": pending_review,
                    "critical_results": critical_results,
                    "approved_today": approved_today,
                    "rejected_today": rejected_today,
                },
            },
            status=status.HTTP_200_OK,
        )


class AccountantDashboardView(APIView):
    """Billing summary for the requesting accountant."""

    permission_classes = [IsAuthenticated, IsAccountant]

    def get(self, request):
        from apps.billing.models import Invoice, Payment

        user = request.user
        today_start, today_end = _today_range()
        month_start, month_end = _month_range()

        lab_ids = list(
            user.laboratory_memberships.filter(is_active=True).values_list("laboratory_id", flat=True)
        )

        revenue_today = (
            Payment.objects.filter(
                invoice__laboratory__in=lab_ids,
                status="completed",
                paid_at__range=(today_start, today_end),
            ).aggregate(total=Sum("amount"))["total"]
            or 0
        )

        revenue_this_month = (
            Payment.objects.filter(
                invoice__laboratory__in=lab_ids,
                status="completed",
                paid_at__range=(month_start, month_end),
            ).aggregate(total=Sum("amount"))["total"]
            or 0
        )

        outstanding = Invoice.objects.filter(
            laboratory__in=lab_ids,
            status__in=["issued", "partially_paid", "overdue"],
        )
        outstanding_invoices = outstanding.count()
        outstanding_amount = outstanding.aggregate(total=Sum("amount_due"))["total"] or 0

        today_payments = Payment.objects.filter(
            invoice__laboratory__in=lab_ids,
            status="completed",
            paid_at__range=(today_start, today_end),
        ).count()

        return Response(
            {
                "success": True,
                "data": {
                    "revenue_today": float(revenue_today),
                    "revenue_this_month": float(revenue_this_month),
                    "outstanding_invoices": outstanding_invoices,
                    "outstanding_amount": float(outstanding_amount),
                    "today_payments": today_payments,
                },
            },
            status=status.HTTP_200_OK,
        )
