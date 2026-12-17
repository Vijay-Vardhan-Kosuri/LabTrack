"""
LabTrack Equipment Models
Tracks lab instruments, their maintenance schedules, and calibration records.
"""
from decimal import Decimal
from django.db import models
from django.utils import timezone
from apps.core.models import UUIDTimestampedModel


class Equipment(UUIDTimestampedModel):
    """A laboratory instrument or device."""

    CATEGORY_CHOICES = [
        ("analyzer", "Analyzer"),
        ("centrifuge", "Centrifuge"),
        ("microscope", "Microscope"),
        ("incubator", "Incubator"),
        ("refrigerator", "Refrigerator"),
        ("other", "Other"),
    ]

    STATUS_ACTIVE = "active"
    STATUS_MAINTENANCE = "under_maintenance"
    STATUS_OUT_OF_SERVICE = "out_of_service"
    STATUS_DECOMMISSIONED = "decommissioned"

    STATUS_CHOICES = [
        (STATUS_ACTIVE, "Active"),
        (STATUS_MAINTENANCE, "Under Maintenance"),
        (STATUS_OUT_OF_SERVICE, "Out of Service"),
        (STATUS_DECOMMISSIONED, "Decommissioned"),
    ]

    laboratory = models.ForeignKey(
        "laboratory.Laboratory", on_delete=models.PROTECT, related_name="equipment_items"
    )
    department = models.ForeignKey(
        "laboratory.Department",
        null=True,
        blank=True,
        on_delete=models.SET_NULL,
        related_name="equipment_items",
    )

    name = models.CharField(max_length=200)
    equipment_code = models.CharField(max_length=50)
    category = models.CharField(max_length=20, choices=CATEGORY_CHOICES, default="other")
    manufacturer = models.CharField(max_length=200, blank=True)
    model_number = models.CharField(max_length=100, blank=True)
    serial_number = models.CharField(max_length=100, blank=True)

    installation_date = models.DateField(null=True, blank=True)
    warranty_expiry = models.DateField(null=True, blank=True)

    status = models.CharField(max_length=25, choices=STATUS_CHOICES, default=STATUS_ACTIVE, db_index=True)
    location = models.CharField(max_length=200, blank=True)
    is_active = models.BooleanField(default=True)

    class Meta:
        db_table = "equipment"
        unique_together = [("laboratory", "equipment_code")]
        indexes = [
            models.Index(fields=["laboratory", "status"]),
            models.Index(fields=["category"]),
        ]

    def __str__(self):
        return f"{self.equipment_code} – {self.name} ({self.laboratory.code})"


class EquipmentMaintenance(UUIDTimestampedModel):
    """A maintenance record for a piece of equipment."""

    MAINTENANCE_TYPE_CHOICES = [
        ("preventive", "Preventive"),
        ("corrective", "Corrective"),
        ("calibration", "Calibration"),
    ]

    STATUS_SCHEDULED = "scheduled"
    STATUS_COMPLETED = "completed"
    STATUS_CANCELLED = "cancelled"

    STATUS_CHOICES = [
        (STATUS_SCHEDULED, "Scheduled"),
        (STATUS_COMPLETED, "Completed"),
        (STATUS_CANCELLED, "Cancelled"),
    ]

    equipment = models.ForeignKey(
        Equipment, on_delete=models.CASCADE, related_name="maintenance_records"
    )
    maintenance_type = models.CharField(max_length=20, choices=MAINTENANCE_TYPE_CHOICES)
    performed_by = models.CharField(max_length=200, blank=True)  # External vendor name
    performed_by_user = models.ForeignKey(
        "accounts.User",
        null=True,
        blank=True,
        on_delete=models.SET_NULL,
        related_name="maintenance_records",
    )
    performed_at = models.DateTimeField(default=timezone.now)
    next_due_at = models.DateTimeField(null=True, blank=True)
    description = models.TextField(blank=True)
    cost = models.DecimalField(
        max_digits=12, decimal_places=2, null=True, blank=True
    )
    status = models.CharField(max_length=15, choices=STATUS_CHOICES, default=STATUS_SCHEDULED)

    class Meta:
        db_table = "equipment_maintenance"
        ordering = ["-performed_at"]
        indexes = [
            models.Index(fields=["equipment", "-performed_at"]),
        ]

    def __str__(self):
        return f"{self.equipment.equipment_code} – {self.maintenance_type} on {self.performed_at:%Y-%m-%d}"


class EquipmentCalibration(UUIDTimestampedModel):
    """A calibration record for a piece of equipment."""

    RESULT_CHOICES = [
        ("passed", "Passed"),
        ("failed", "Failed"),
    ]

    equipment = models.ForeignKey(
        Equipment, on_delete=models.CASCADE, related_name="calibrations"
    )
    calibrated_by = models.CharField(max_length=200)
    calibration_date = models.DateField()
    next_calibration_date = models.DateField()
    result = models.CharField(max_length=10, choices=RESULT_CHOICES)
    certificate_number = models.CharField(max_length=100, blank=True)
    notes = models.TextField(blank=True)

    class Meta:
        db_table = "equipment_calibrations"
        ordering = ["-calibration_date"]
        indexes = [
            models.Index(fields=["equipment", "-calibration_date"]),
        ]

    def __str__(self):
        return (
            f"{self.equipment.equipment_code} calibration {self.calibration_date} – {self.result}"
        )
