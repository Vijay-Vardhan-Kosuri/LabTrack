"""
LabTrack Quality Control Models
Tracks control materials, QC records, and Westgard-style rules.
"""
from django.db import models
from django.utils import timezone
from apps.core.models import UUIDTimestampedModel


class ControlMaterial(UUIDTimestampedModel):
    """A reference control material used to verify analytical accuracy."""

    LEVEL_CHOICES = [
        ("low", "Low"),
        ("normal", "Normal"),
        ("high", "High"),
    ]

    laboratory = models.ForeignKey(
        "laboratory.Laboratory", on_delete=models.CASCADE, related_name="control_materials"
    )
    name = models.CharField(max_length=200)
    lot_number = models.CharField(max_length=100)
    manufacturer = models.CharField(max_length=200, blank=True)
    expiry_date = models.DateField()
    level = models.CharField(max_length=10, choices=LEVEL_CHOICES)
    target_mean = models.DecimalField(max_digits=15, decimal_places=4)
    target_sd = models.DecimalField(max_digits=15, decimal_places=4)
    unit = models.CharField(max_length=50, blank=True)
    is_active = models.BooleanField(default=True)

    class Meta:
        db_table = "qc_control_materials"
        ordering = ["name", "level"]
        indexes = [
            models.Index(fields=["laboratory", "is_active"]),
        ]

    def __str__(self):
        return f"{self.name} ({self.lot_number}) – {self.level}"

    @property
    def is_expired(self):
        return self.expiry_date < timezone.now().date()


class QCRecord(UUIDTimestampedModel):
    """
    A single quality control measurement result.
    Tracks whether the run passed or failed based on observed vs target values.
    """

    STATUS_PENDING_REVIEW = "pending_review"
    STATUS_PASSED = "passed"
    STATUS_FAILED = "failed"
    STATUS_INVALIDATED = "invalidated"

    STATUS_CHOICES = [
        (STATUS_PENDING_REVIEW, "Pending Review"),
        (STATUS_PASSED, "Passed"),
        (STATUS_FAILED, "Failed"),
        (STATUS_INVALIDATED, "Invalidated"),
    ]

    laboratory = models.ForeignKey(
        "laboratory.Laboratory", on_delete=models.CASCADE, related_name="qc_records"
    )
    test = models.ForeignKey(
        "test_catalog.DiagnosticTest",
        on_delete=models.PROTECT,
        related_name="qc_records",
    )
    equipment = models.ForeignKey(
        "equipment.Equipment",
        null=True,
        blank=True,
        on_delete=models.SET_NULL,
        related_name="qc_records",
    )
    control_material = models.ForeignKey(
        ControlMaterial, on_delete=models.PROTECT, related_name="qc_records"
    )
    performed_by = models.ForeignKey(
        "accounts.User", on_delete=models.PROTECT, related_name="qc_records"
    )
    performed_at = models.DateTimeField(default=timezone.now)

    observed_value = models.DecimalField(max_digits=15, decimal_places=4)
    passed = models.BooleanField()
    deviation_from_mean = models.DecimalField(max_digits=15, decimal_places=4, null=True, blank=True)

    notes = models.TextField(blank=True)
    corrective_action = models.TextField(blank=True)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default=STATUS_PENDING_REVIEW)

    class Meta:
        db_table = "qc_records"
        ordering = ["-performed_at"]
        indexes = [
            models.Index(fields=["laboratory", "-performed_at"]),
            models.Index(fields=["test", "-performed_at"]),
            models.Index(fields=["status"]),
        ]

    def __str__(self):
        result = "PASS" if self.passed else "FAIL"
        return f"QC {self.test} @ {self.performed_at:%Y-%m-%d} – {result}"

    def calculate_deviation(self):
        """
        Compute deviation from mean in units of standard deviation (z-score style).
        Stores the result on `deviation_from_mean`.
        """
        cm = self.control_material
        if cm.target_sd and cm.target_sd != 0:
            self.deviation_from_mean = (self.observed_value - cm.target_mean) / cm.target_sd
        else:
            self.deviation_from_mean = None


class QCRule(UUIDTimestampedModel):
    """
    A quality control rule (e.g., Westgard rules) applied to a specific test.
    Used to automatically flag failing QC records.
    """

    laboratory = models.ForeignKey(
        "laboratory.Laboratory", on_delete=models.CASCADE, related_name="qc_rules"
    )
    test = models.ForeignKey(
        "test_catalog.DiagnosticTest",
        on_delete=models.PROTECT,
        related_name="qc_rules",
    )
    name = models.CharField(max_length=100)  # e.g. "1-2s", "1-3s", "2-2s"
    rule_type = models.CharField(max_length=50)  # e.g. "warning", "rejection"
    threshold_value = models.DecimalField(max_digits=10, decimal_places=4)
    is_active = models.BooleanField(default=True)
    description = models.TextField(blank=True)

    class Meta:
        db_table = "qc_rules"
        ordering = ["test", "name"]

    def __str__(self):
        return f"{self.test} – {self.name} ({self.rule_type})"
