"""
LabTrack Results Models
Stores diagnostic test results with full audit trail and review workflow.
"""
from django.db import models
from django.utils import timezone
from apps.core.models import UUIDTimestampedModel


class TestResult(UUIDTimestampedModel):
    """
    The result for a single diagnostic test on a specific sample.
    Goes through an enter → submit → approve workflow.
    """

    # --- Status constants ---
    STATUS_PENDING = "pending"
    STATUS_IN_PROGRESS = "in_progress"
    STATUS_ENTERED = "entered"
    STATUS_SUBMITTED = "submitted"
    STATUS_UNDER_REVIEW = "under_review"
    STATUS_APPROVED = "approved"
    STATUS_REJECTED = "rejected"
    STATUS_CORRECTED = "corrected"

    STATUS_CHOICES = [
        (STATUS_PENDING, "Pending"),
        (STATUS_IN_PROGRESS, "In Progress"),
        (STATUS_ENTERED, "Entered"),
        (STATUS_SUBMITTED, "Submitted"),
        (STATUS_UNDER_REVIEW, "Under Review"),
        (STATUS_APPROVED, "Approved"),
        (STATUS_REJECTED, "Rejected"),
        (STATUS_CORRECTED, "Corrected"),
    ]

    ABNORMALITY_CHOICES = [
        ("", "Normal"),
        ("normal", "Normal"),
        ("low", "Low"),
        ("high", "High"),
        ("critical_low", "Critical Low"),
        ("critical_high", "Critical High"),
    ]

    laboratory = models.ForeignKey(
        "laboratory.Laboratory", on_delete=models.PROTECT, related_name="test_results"
    )
    test_order = models.ForeignKey(
        "test_catalog.TestOrder", on_delete=models.PROTECT, related_name="results"
    )
    test_order_item = models.ForeignKey(
        "test_catalog.TestOrderItem", on_delete=models.PROTECT, related_name="results"
    )
    test = models.ForeignKey(
        "test_catalog.DiagnosticTest", on_delete=models.PROTECT, related_name="results"
    )
    sample = models.ForeignKey(
        "sample_collection.Sample", on_delete=models.PROTECT, related_name="results"
    )
    performed_by = models.ForeignKey(
        "accounts.User",
        null=True,
        blank=True,
        on_delete=models.SET_NULL,
        related_name="performed_results",
    )

    # Workflow
    status = models.CharField(
        max_length=20, choices=STATUS_CHOICES, default=STATUS_PENDING, db_index=True
    )

    # Result values
    result_value = models.TextField(blank=True)
    result_numeric = models.DecimalField(max_digits=15, decimal_places=4, null=True, blank=True)
    unit = models.CharField(max_length=50, blank=True)
    reference_range_display = models.CharField(max_length=200, blank=True)

    # Abnormality
    is_abnormal = models.BooleanField(default=False)
    is_critical = models.BooleanField(default=False)
    abnormality_indicator = models.CharField(
        max_length=15, choices=ABNORMALITY_CHOICES, blank=True, default=""
    )

    # Notes
    technician_remarks = models.TextField(blank=True)
    rejection_reason = models.TextField(blank=True)

    # Equipment used
    equipment_used = models.ForeignKey(
        "equipment.Equipment",
        null=True,
        blank=True,
        on_delete=models.SET_NULL,
        related_name="used_for_results",
    )

    # Timestamps
    entered_at = models.DateTimeField(null=True, blank=True)
    submitted_at = models.DateTimeField(null=True, blank=True)
    approved_at = models.DateTimeField(null=True, blank=True)
    approved_by = models.ForeignKey(
        "accounts.User",
        null=True,
        blank=True,
        on_delete=models.SET_NULL,
        related_name="approved_results",
    )

    version = models.PositiveIntegerField(default=1)

    class Meta:
        db_table = "test_results"
        indexes = [
            models.Index(fields=["laboratory", "status"]),
            models.Index(fields=["test_order", "status"]),
            models.Index(fields=["performed_by", "status"]),
            models.Index(fields=["is_critical", "status"]),
        ]

    def __str__(self):
        return f"Result {self.id} – {self.test} [{self.status}]"


class ResultVersion(UUIDTimestampedModel):
    """Immutable audit trail entry for every result value change."""

    result = models.ForeignKey(TestResult, on_delete=models.CASCADE, related_name="versions")
    version_number = models.PositiveIntegerField()
    result_value = models.TextField()
    result_numeric = models.DecimalField(max_digits=15, decimal_places=4, null=True, blank=True)
    changed_by = models.ForeignKey(
        "accounts.User", on_delete=models.PROTECT, related_name="result_version_changes"
    )
    changed_at = models.DateTimeField(default=timezone.now)
    change_reason = models.TextField(blank=True)

    class Meta:
        db_table = "result_versions"
        ordering = ["-version_number"]
        unique_together = [("result", "version_number")]

    def __str__(self):
        return f"Result {self.result_id} v{self.version_number}"


class ResultReview(UUIDTimestampedModel):
    """A pathologist's review action on a submitted result."""

    ACTION_APPROVED = "approved"
    ACTION_REJECTED = "rejected"
    ACTION_CORRECTION_REQUESTED = "correction_requested"

    ACTION_CHOICES = [
        (ACTION_APPROVED, "Approved"),
        (ACTION_REJECTED, "Rejected"),
        (ACTION_CORRECTION_REQUESTED, "Correction Requested"),
    ]

    result = models.ForeignKey(TestResult, on_delete=models.CASCADE, related_name="reviews")
    reviewed_by = models.ForeignKey(
        "accounts.User", on_delete=models.PROTECT, related_name="result_reviews"
    )
    action = models.CharField(max_length=25, choices=ACTION_CHOICES)
    comments = models.TextField(blank=True)
    reviewed_at = models.DateTimeField(default=timezone.now)

    class Meta:
        db_table = "result_reviews"
        ordering = ["-reviewed_at"]

    def __str__(self):
        return f"Review of Result {self.result_id} – {self.action}"
