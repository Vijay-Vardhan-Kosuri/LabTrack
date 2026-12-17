"""
LabTrack Reports Views
"""
import logging
from django.utils import timezone
from django.http import FileResponse, Http404
from rest_framework import viewsets, status
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated, AllowAny
from django_filters.rest_framework import DjangoFilterBackend
from rest_framework.filters import SearchFilter, OrderingFilter

from .models import DiagnosticReport, ReportResult, ReportApproval
from .serializers import (
    DiagnosticReportSerializer,
    DiagnosticReportListSerializer,
    ReportApprovalSerializer,
)
from apps.core.permissions import IsPathologist, IsLabAdmin, IsLabStaff
from apps.accounts.constants import Role

logger = logging.getLogger("apps.reports")


def _get_lab_ids(user):
    if user.has_role(Role.SUPER_ADMIN):
        return None
    return list(
        user.laboratory_memberships.filter(is_active=True).values_list("laboratory_id", flat=True)
    )


class DiagnosticReportViewSet(viewsets.ModelViewSet):
    """
    Endpoints for the diagnostic report lifecycle.
    - generate: create a draft report from approved results
    - approve:  pathologist approves, triggering PDF generation
    - release:  make report available to patient
    - download: stream the PDF file
    - verify:   public endpoint to validate a report by its verification code
    """

    filter_backends = [DjangoFilterBackend, SearchFilter, OrderingFilter]
    filterset_fields = ["status", "is_critical"]
    search_fields = ["report_number", "patient__first_name", "patient__last_name"]
    ordering_fields = ["created_at", "approved_at", "released_at"]
    ordering = ["-created_at"]

    def get_permissions(self):
        if self.action in ["approve", "release"]:
            return [IsAuthenticated(), IsPathologist()]
        if self.action == "destroy":
            return [IsAuthenticated(), IsLabAdmin()]
        if self.action == "verify":
            return [AllowAny()]
        return [IsAuthenticated(), IsLabStaff()]

    def get_serializer_class(self):
        if self.action == "list":
            return DiagnosticReportListSerializer
        return DiagnosticReportSerializer

    def get_queryset(self):
        user = self.request.user
        lab_ids = _get_lab_ids(user)
        qs = DiagnosticReport.objects.select_related(
            "laboratory", "patient", "test_order",
            "generated_by", "approved_by", "released_by",
        ).prefetch_related("report_results__result__test")
        if lab_ids is None:
            return qs
        return qs.filter(laboratory__in=lab_ids)

    # ------------------------------------------------------------------ #
    #  Custom actions                                                       #
    # ------------------------------------------------------------------ #

    @action(detail=False, methods=["post"], permission_classes=[IsAuthenticated, IsLabStaff])
    def generate(self, request):
        """
        Generate a draft DiagnosticReport for a TestOrder.
        Collects all approved results for the order and links them.
        """
        from apps.test_catalog.models import TestOrder
        from apps.results.models import TestResult

        order_id = request.data.get("test_order")
        if not order_id:
            return Response(
                {"success": False, "detail": "test_order is required."},
                status=status.HTTP_400_BAD_REQUEST,
            )

        try:
            order = TestOrder.objects.select_related("patient", "laboratory").get(id=order_id)
        except TestOrder.DoesNotExist:
            return Response(
                {"success": False, "detail": "TestOrder not found."},
                status=status.HTTP_404_NOT_FOUND,
            )

        # Check the requesting user's lab membership
        lab_ids = _get_lab_ids(request.user)
        if lab_ids is not None and str(order.laboratory_id) not in [str(x) for x in lab_ids]:
            return Response(
                {"success": False, "detail": "You do not have access to this laboratory."},
                status=status.HTTP_403_FORBIDDEN,
            )

        approved_results = TestResult.objects.filter(
            test_order=order, status=TestResult.STATUS_APPROVED
        )

        if not approved_results.exists():
            return Response(
                {"success": False, "detail": "No approved results found for this order."},
                status=status.HTTP_400_BAD_REQUEST,
            )

        # Check if a non-cancelled report already exists for this order
        existing = DiagnosticReport.objects.filter(
            test_order=order
        ).exclude(status=DiagnosticReport.STATUS_CANCELLED).first()
        if existing:
            return Response(
                {
                    "success": False,
                    "detail": f"A report already exists for this order: {existing.report_number}.",
                },
                status=status.HTTP_409_CONFLICT,
            )

        is_critical = approved_results.filter(is_critical=True).exists()

        report = DiagnosticReport.objects.create(
            report_number=DiagnosticReport.generate_report_number(),
            laboratory=order.laboratory,
            patient=order.patient,
            test_order=order,
            status=DiagnosticReport.STATUS_DRAFT,
            generated_by=request.user,
            verification_code=DiagnosticReport.generate_verification_code(),
            is_critical=is_critical,
        )

        for idx, result in enumerate(approved_results.order_by("test__name")):
            ReportResult.objects.create(report=report, result=result, display_order=idx)

        # Move to pending approval
        report.status = DiagnosticReport.STATUS_PENDING_APPROVAL
        report.save(update_fields=["status"])

        return Response(
            {"success": True, "data": DiagnosticReportSerializer(report).data},
            status=status.HTTP_201_CREATED,
        )

    @action(detail=True, methods=["post"], permission_classes=[IsAuthenticated, IsPathologist])
    def approve(self, request, pk=None):
        """Pathologist approves the report and triggers PDF generation."""
        report = self.get_object()

        if report.status != DiagnosticReport.STATUS_PENDING_APPROVAL:
            return Response(
                {"success": False, "detail": "Only pending-approval reports can be approved."},
                status=status.HTTP_400_BAD_REQUEST,
            )

        comments = request.data.get("comments", "")
        pathologist_remarks = request.data.get("pathologist_remarks", "")

        ReportApproval.objects.create(
            report=report,
            action=ReportApproval.ACTION_APPROVED,
            performed_by=request.user,
            comments=comments,
        )

        report.status = DiagnosticReport.STATUS_APPROVED
        report.approved_by = request.user
        report.approved_at = timezone.now()
        if pathologist_remarks:
            report.pathologist_remarks = pathologist_remarks
        report.save(update_fields=["status", "approved_by", "approved_at", "pathologist_remarks"])

        # Trigger PDF generation asynchronously
        try:
            from apps.reports.tasks import generate_pdf_report_task
            generate_pdf_report_task.delay(str(report.id))
        except Exception:
            logger.warning("Could not queue PDF generation for report %s", report.id)

        return Response(
            {"success": True, "data": DiagnosticReportSerializer(report).data},
            status=status.HTTP_200_OK,
        )

    @action(detail=True, methods=["post"], permission_classes=[IsAuthenticated, IsPathologist])
    def release(self, request, pk=None):
        """Release an approved report to the patient and trigger notification."""
        report = self.get_object()

        if report.status != DiagnosticReport.STATUS_APPROVED:
            return Response(
                {"success": False, "detail": "Only approved reports can be released."},
                status=status.HTTP_400_BAD_REQUEST,
            )

        report.status = DiagnosticReport.STATUS_RELEASED
        report.released_by = request.user
        report.released_at = timezone.now()
        report.save(update_fields=["status", "released_by", "released_at"])

        # Fire notification
        try:
            from apps.notifications.models import Notification
            from apps.notifications.tasks import send_notification_task

            patient_user = getattr(report.patient, "user", None)
            if patient_user:
                notification = Notification.objects.create(
                    recipient=patient_user,
                    laboratory=report.laboratory,
                    notification_type="report_ready",
                    title="Your Report is Ready",
                    message=(
                        f"Dear {report.patient.full_name},\n\n"
                        f"Your diagnostic report {report.report_number} is now available."
                    ),
                    reference_type="DiagnosticReport",
                    reference_id=str(report.id),
                )
                send_notification_task.delay(str(notification.id))
        except Exception:
            logger.warning("Could not send release notification for report %s", report.id)

        return Response(
            {"success": True, "data": DiagnosticReportSerializer(report).data},
            status=status.HTTP_200_OK,
        )

    @action(detail=True, methods=["get"], permission_classes=[IsAuthenticated, IsLabStaff])
    def download(self, request, pk=None):
        """Stream the report's PDF file to the client."""
        report = self.get_object()

        if not report.pdf_file:
            return Response(
                {"success": False, "detail": "PDF has not been generated yet."},
                status=status.HTTP_404_NOT_FOUND,
            )

        try:
            pdf_file = report.pdf_file.open("rb")
            response = FileResponse(pdf_file, content_type="application/pdf")
            response["Content-Disposition"] = (
                f'attachment; filename="{report.report_number}.pdf"'
            )
            return response
        except (FileNotFoundError, ValueError) as exc:
            logger.error("PDF file not found for report %s: %s", report.id, exc)
            return Response(
                {"success": False, "detail": "PDF file not found on server."},
                status=status.HTTP_404_NOT_FOUND,
            )

    @action(detail=False, methods=["get"], permission_classes=[AllowAny])
    def verify(self, request):
        """
        Public endpoint to verify a report by its verification code.
        Returns minimal report information without sensitive data.
        """
        code = request.query_params.get("code")
        if not code:
            return Response(
                {"success": False, "detail": "A verification code must be provided via ?code="},
                status=status.HTTP_400_BAD_REQUEST,
            )

        try:
            report = DiagnosticReport.objects.select_related("laboratory", "patient").get(
                verification_code=code
            )
        except DiagnosticReport.DoesNotExist:
            return Response(
                {"success": False, "detail": "No report found with this verification code."},
                status=status.HTTP_404_NOT_FOUND,
            )

        return Response(
            {
                "success": True,
                "valid": True,
                "data": {
                    "report_number": report.report_number,
                    "patient_name": report.patient.full_name,
                    "laboratory": report.laboratory.name,
                    "status": report.status,
                    "released_at": report.released_at.isoformat() if report.released_at else None,
                    "is_critical": report.is_critical,
                },
            },
            status=status.HTTP_200_OK,
        )
