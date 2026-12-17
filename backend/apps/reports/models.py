"""
LabTrack Reports Models
Diagnostic reports generated from approved test results.
"""
import uuid
from django.db import models
from django.utils import timezone
from apps.core.models import UUIDTimestampedModel


class DiagnosticReport(UUIDTimestampedModel):
    """A compiled diagnostic report for a test order."""

    STATUS_DRAFT = "draft"
    STATUS_PENDING_APPROVAL = "pending_approval"
    STATUS_APPROVED = "approved"
    STATUS_RELEASED = "released"
    STATUS_CANCELLED = "cancelled"

    STATUS_CHOICES = [
        (STATUS_DRAFT, "Draft"),
        (STATUS_PENDING_APPROVAL, "Pending Approval"),
        (STATUS_APPROVED, "Approved"),
        (STATUS_RELEASED, "Released"),
        (STATUS_CANCELLED, "Cancelled"),
    ]

    report_number = models.CharField(max_length=50, unique=True, db_index=True)
    laboratory = models.ForeignKey(
        "laboratory.Laboratory", on_delete=models.PROTECT, related_name="reports"
    )
    patient = models.ForeignKey(
        "patients.Patient", on_delete=models.PROTECT, related_name="reports"
    )
    test_order = models.ForeignKey(
        "test_catalog.TestOrder", on_delete=models.PROTECT, related_name="reports"
    )
    results = models.ManyToManyField(
        "results.TestResult", through="ReportResult", related_name="diagnostic_reports"
    )

    status = models.CharField(
        max_length=20, choices=STATUS_CHOICES, default=STATUS_DRAFT, db_index=True
    )

    generated_by = models.ForeignKey(
        "accounts.User",
        null=True,
        blank=True,
        on_delete=models.SET_NULL,
        related_name="generated_reports",
    )
    approved_by = models.ForeignKey(
        "accounts.User",
        null=True,
        blank=True,
        on_delete=models.SET_NULL,
        related_name="approved_reports",
    )
    approved_at = models.DateTimeField(null=True, blank=True)
    released_by = models.ForeignKey(
        "accounts.User",
        null=True,
        blank=True,
        on_delete=models.SET_NULL,
        related_name="released_reports",
    )
    released_at = models.DateTimeField(null=True, blank=True)

    pathologist_remarks = models.TextField(blank=True)
    pdf_file = models.FileField(upload_to="reports/", null=True, blank=True)
    pdf_generated_at = models.DateTimeField(null=True, blank=True)
    verification_code = models.CharField(max_length=64, blank=True, db_index=True)
    is_critical = models.BooleanField(default=False)

    class Meta:
        db_table = "diagnostic_reports"
        ordering = ["-created_at"]
        indexes = [
            models.Index(fields=["laboratory", "status"]),
            models.Index(fields=["patient", "-created_at"]),
            models.Index(fields=["test_order"]),
        ]

    def __str__(self):
        return f"{self.report_number} – {self.patient.full_name} [{self.status}]"

    @staticmethod
    def generate_report_number():
        date_str = timezone.now().strftime("%Y%m%d")
        short = uuid.uuid4().hex[:6].upper()
        return f"RPT-{date_str}-{short}"

    @staticmethod
    def generate_verification_code():
        import secrets
        return secrets.token_urlsafe(32)


class ReportResult(UUIDTimestampedModel):
    """Junction model linking a DiagnosticReport to a TestResult with display ordering."""

    report = models.ForeignKey(DiagnosticReport, on_delete=models.CASCADE, related_name="report_results")
    result = models.ForeignKey(
        "results.TestResult", on_delete=models.PROTECT, related_name="report_results"
    )
    display_order = models.PositiveIntegerField(default=0)

    class Meta:
        db_table = "report_results"
        ordering = ["display_order"]
        unique_together = [("report", "result")]


class ReportApproval(UUIDTimestampedModel):
    """An approval or rejection action taken on a report."""

    ACTION_APPROVED = "approved"
    ACTION_REJECTED = "rejected"

    ACTION_CHOICES = [
        (ACTION_APPROVED, "Approved"),
        (ACTION_REJECTED, "Rejected"),
    ]

    report = models.ForeignKey(
        DiagnosticReport, on_delete=models.CASCADE, related_name="approvals"
    )
    action = models.CharField(max_length=15, choices=ACTION_CHOICES)
    performed_by = models.ForeignKey(
        "accounts.User", on_delete=models.PROTECT, related_name="report_approvals"
    )
    comments = models.TextField(blank=True)
    performed_at = models.DateTimeField(default=timezone.now)

    class Meta:
        db_table = "report_approvals"
        ordering = ["-performed_at"]

    def __str__(self):
        return f"{self.action} on {self.report.report_number} by {self.performed_by.email}"
