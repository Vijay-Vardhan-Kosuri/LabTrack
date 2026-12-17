"""
LabTrack Results Views
"""
import logging
from decimal import Decimal
from django.utils import timezone
from rest_framework import viewsets, status
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
from django_filters.rest_framework import DjangoFilterBackend
from rest_framework.filters import SearchFilter, OrderingFilter

from .models import TestResult, ResultVersion, ResultReview
from .serializers import (
    TestResultSerializer,
    TestResultListSerializer,
    ResultVersionSerializer,
    ResultReviewSerializer,
)
from apps.core.permissions import IsLabTechnician, IsPathologist, IsLabStaff
from apps.accounts.constants import Role

logger = logging.getLogger("apps.results")


def _get_lab_ids(user):
    if user.has_role(Role.SUPER_ADMIN):
        return None
    return list(
        user.laboratory_memberships.filter(is_active=True).values_list("laboratory_id", flat=True)
    )


def _check_reference_range(result: TestResult):
    """
    Compare result_numeric against the test's reference ranges and update
    is_abnormal, is_critical, and abnormality_indicator accordingly.
    """
    if result.result_numeric is None:
        return

    test = result.test
    patient = None
    try:
        patient = result.test_order.patient
    except AttributeError:
        pass

    gender = getattr(patient, "gender", "all") or "all"
    age = None
    if patient and hasattr(patient, "date_of_birth") and patient.date_of_birth:
        from datetime import date
        today = date.today()
        age = (today - patient.date_of_birth).days // 365

    # Fetch applicable reference range
    ranges = test.reference_ranges.filter(is_active=True)
    if gender in ("male", "female"):
        ranges = ranges.filter(gender__in=[gender, "all"])
    else:
        ranges = ranges.filter(gender="all")

    if age is not None:
        ranges = ranges.filter(
            age_min_years__isnull=True, age_max_years__isnull=True
        ) | ranges.filter(
            age_min_years__lte=age, age_max_years__gte=age
        )

    ref = ranges.first()
    if not ref:
        return

    val = result.result_numeric

    if ref.critical_low is not None and val < ref.critical_low:
        result.is_abnormal = True
        result.is_critical = True
        result.abnormality_indicator = "critical_low"
    elif ref.critical_high is not None and val > ref.critical_high:
        result.is_abnormal = True
        result.is_critical = True
        result.abnormality_indicator = "critical_high"
    elif ref.normal_min is not None and val < ref.normal_min:
        result.is_abnormal = True
        result.is_critical = False
        result.abnormality_indicator = "low"
    elif ref.normal_max is not None and val > ref.normal_max:
        result.is_abnormal = True
        result.is_critical = False
        result.abnormality_indicator = "high"
    else:
        result.is_abnormal = False
        result.is_critical = False
        result.abnormality_indicator = "normal"

    if ref.get_normal_range_display:
        result.reference_range_display = ref.get_normal_range_display()


class TestResultViewSet(viewsets.ModelViewSet):
    """
    Endpoints for the full test result lifecycle.
    - Technicians enter and submit results.
    - Pathologists approve, reject, or request corrections.
    """

    filter_backends = [DjangoFilterBackend, SearchFilter, OrderingFilter]
    filterset_fields = ["status", "is_abnormal", "is_critical", "test", "performed_by"]
    search_fields = ["test__name", "test_order__order_id"]
    ordering_fields = ["created_at", "entered_at", "approved_at", "status"]
    ordering = ["-created_at"]

    def get_permissions(self):
        if self.action in ["enter_result", "submit_for_review"]:
            return [IsAuthenticated(), IsLabTechnician()]
        if self.action in ["approve", "reject", "request_correction"]:
            return [IsAuthenticated(), IsPathologist()]
        if self.action == "destroy":
            return [IsAuthenticated(), IsPathologist()]
        return [IsAuthenticated(), IsLabStaff()]

    def get_serializer_class(self):
        if self.action == "list":
            return TestResultListSerializer
        return TestResultSerializer

    def get_queryset(self):
        user = self.request.user
        lab_ids = _get_lab_ids(user)

        qs = TestResult.objects.select_related(
            "laboratory", "test_order", "test_order_item",
            "test", "sample", "performed_by", "approved_by", "equipment_used",
        )

        if lab_ids is None:
            return qs

        # Technicians see their own results or unassigned pending results in their lab
        if user.has_role(Role.LAB_TECHNICIAN) and not user.has_any_role(
            [Role.LAB_ADMIN, Role.PATHOLOGIST, Role.SUPER_ADMIN]
        ):
            from django.db.models import Q
            return qs.filter(Q(performed_by=user) | Q(performed_by__isnull=True), laboratory__in=lab_ids)

        return qs.filter(laboratory__in=lab_ids)

    # ------------------------------------------------------------------ #
    #  Custom actions                                                       #
    # ------------------------------------------------------------------ #

    @action(detail=True, methods=["post"], permission_classes=[IsAuthenticated, IsLabTechnician])
    def enter_result(self, request, pk=None):
        """Technician enters result values and flags abnormalities."""
        result = self.get_object()

        if result.status not in (
            TestResult.STATUS_PENDING,
            TestResult.STATUS_IN_PROGRESS,
            TestResult.STATUS_REJECTED,
        ):
            return Response(
                {"success": False, "detail": f"Cannot enter result with status '{result.status}'."},
                status=status.HTTP_400_BAD_REQUEST,
            )

        result_value = request.data.get("result_value", "")
        result_numeric_raw = request.data.get("result_numeric")
        unit = request.data.get("unit", "")
        technician_remarks = request.data.get("technician_remarks", "")
        equipment_id = request.data.get("equipment_used")

        result.result_value = result_value
        result.unit = unit or result.unit
        result.technician_remarks = technician_remarks
        result.performed_by = request.user

        if result_numeric_raw is not None:
            try:
                result.result_numeric = Decimal(str(result_numeric_raw))
            except Exception:
                return Response(
                    {"success": False, "detail": "result_numeric must be a valid number."},
                    status=status.HTTP_400_BAD_REQUEST,
                )
            # Try reference range check (best-effort; failures are non-fatal)
            try:
                _check_reference_range(result)
            except Exception:
                logger.exception("Reference range check failed for result %s", result.id)

        if equipment_id:
            from apps.equipment.models import Equipment
            try:
                result.equipment_used = Equipment.objects.get(id=equipment_id)
            except Equipment.DoesNotExist:
                pass

        # Save a version snapshot before overwriting
        old_version = result.version
        ResultVersion.objects.create(
            result=result,
            version_number=old_version,
            result_value=result.result_value,
            result_numeric=result.result_numeric,
            changed_by=request.user,
            change_reason="Result entered",
        )

        result.version += 1
        result.status = TestResult.STATUS_ENTERED
        result.entered_at = timezone.now()
        result.save()

        return Response(
            {"success": True, "data": TestResultSerializer(result).data},
            status=status.HTTP_200_OK,
        )

    @action(detail=True, methods=["post"], permission_classes=[IsAuthenticated, IsLabTechnician])
    def submit_for_review(self, request, pk=None):
        """Submit an entered result to the pathologist for review."""
        result = self.get_object()

        if result.status != TestResult.STATUS_ENTERED:
            return Response(
                {"success": False, "detail": "Only entered results can be submitted for review."},
                status=status.HTTP_400_BAD_REQUEST,
            )

        result.status = TestResult.STATUS_SUBMITTED
        result.submitted_at = timezone.now()
        result.save(update_fields=["status", "submitted_at"])

        return Response(
            {"success": True, "data": TestResultSerializer(result).data},
            status=status.HTTP_200_OK,
        )

    @action(detail=True, methods=["post"], permission_classes=[IsAuthenticated, IsPathologist])
    def approve(self, request, pk=None):
        """Pathologist approves the submitted result."""
        result = self.get_object()

        if result.status not in (TestResult.STATUS_SUBMITTED, TestResult.STATUS_UNDER_REVIEW):
            return Response(
                {"success": False, "detail": "Only submitted or under-review results can be approved."},
                status=status.HTTP_400_BAD_REQUEST,
            )

        comments = request.data.get("comments", "")
        ResultReview.objects.create(
            result=result,
            reviewed_by=request.user,
            action=ResultReview.ACTION_APPROVED,
            comments=comments,
        )

        result.status = TestResult.STATUS_APPROVED
        result.approved_by = request.user
        result.approved_at = timezone.now()
        result.save(update_fields=["status", "approved_by", "approved_at"])

        return Response(
            {"success": True, "data": TestResultSerializer(result).data},
            status=status.HTTP_200_OK,
        )

    @action(detail=True, methods=["post"], permission_classes=[IsAuthenticated, IsPathologist])
    def reject(self, request, pk=None):
        """Pathologist rejects the result and sends it back for correction."""
        result = self.get_object()

        if result.status not in (TestResult.STATUS_SUBMITTED, TestResult.STATUS_UNDER_REVIEW):
            return Response(
                {"success": False, "detail": "Only submitted or under-review results can be rejected."},
                status=status.HTTP_400_BAD_REQUEST,
            )

        comments = request.data.get("comments", "")
        rejection_reason = request.data.get("rejection_reason", comments)

        ResultReview.objects.create(
            result=result,
            reviewed_by=request.user,
            action=ResultReview.ACTION_REJECTED,
            comments=comments,
        )

        result.status = TestResult.STATUS_IN_PROGRESS
        result.rejection_reason = rejection_reason
        result.save(update_fields=["status", "rejection_reason"])

        return Response(
            {"success": True, "data": TestResultSerializer(result).data},
            status=status.HTTP_200_OK,
        )

    @action(detail=True, methods=["post"], permission_classes=[IsAuthenticated, IsPathologist])
    def request_correction(self, request, pk=None):
        """Pathologist requests a correction without fully rejecting."""
        result = self.get_object()

        if result.status not in (TestResult.STATUS_SUBMITTED, TestResult.STATUS_UNDER_REVIEW):
            return Response(
                {"success": False, "detail": "Only submitted or under-review results can have corrections requested."},
                status=status.HTTP_400_BAD_REQUEST,
            )

        comments = request.data.get("comments", "")
        ResultReview.objects.create(
            result=result,
            reviewed_by=request.user,
            action=ResultReview.ACTION_CORRECTION_REQUESTED,
            comments=comments,
        )

        result.status = TestResult.STATUS_ENTERED
        result.save(update_fields=["status"])

        return Response(
            {"success": True, "data": TestResultSerializer(result).data},
            status=status.HTTP_200_OK,
        )

    @action(detail=False, methods=["get"], permission_classes=[IsAuthenticated, IsLabStaff])
    def critical_results(self, request):
        """List all critical results for the current user's laboratory."""
        lab_ids = _get_lab_ids(request.user)
        qs = TestResult.objects.filter(
            is_critical=True,
            status__in=[
                TestResult.STATUS_ENTERED,
                TestResult.STATUS_SUBMITTED,
                TestResult.STATUS_UNDER_REVIEW,
                TestResult.STATUS_APPROVED,
            ],
        ).select_related("test", "test_order", "sample", "performed_by")

        if lab_ids is not None:
            qs = qs.filter(laboratory__in=lab_ids)

        serializer = TestResultListSerializer(qs, many=True)
        return Response({"success": True, "data": serializer.data}, status=status.HTTP_200_OK)
