"""
LabTrack Test Allocation Models
Assigns specific tests to laboratory technicians for processing.
"""
from django.db import models
from django.utils import timezone
from apps.core.models import UUIDTimestampedModel


class TestAllocation(UUIDTimestampedModel):
    """
    Links a TestOrderItem to a technician who will process it.
    One allocation per test per sample.
    """

    STATUS_PENDING = "pending"
    STATUS_ASSIGNED = "assigned"
    STATUS_IN_PROGRESS = "in_progress"
    STATUS_COMPLETED = "completed"
    STATUS_CANCELLED = "cancelled"

    STATUS_CHOICES = [
        (STATUS_PENDING, "Pending"),
        (STATUS_ASSIGNED, "Assigned"),
        (STATUS_IN_PROGRESS, "In Progress"),
        (STATUS_COMPLETED, "Completed"),
        (STATUS_CANCELLED, "Cancelled"),
    ]

    PRIORITY_CHOICES = [
        ("routine", "Routine"),
        ("urgent", "Urgent"),
        ("stat", "STAT"),
    ]

    laboratory = models.ForeignKey(
        "laboratory.Laboratory", on_delete=models.PROTECT, related_name="test_allocations"
    )
    test_order = models.ForeignKey(
        "test_catalog.TestOrder", on_delete=models.PROTECT, related_name="allocations"
    )
    test_order_item = models.ForeignKey(
        "test_catalog.TestOrderItem", on_delete=models.PROTECT, related_name="allocations"
    )
    sample = models.ForeignKey(
        "sample_collection.Sample", on_delete=models.PROTECT, related_name="allocations"
    )
    assigned_to = models.ForeignKey(
        "accounts.User",
        null=True,
        blank=True,
        on_delete=models.SET_NULL,
        related_name="assigned_allocations",
    )
    assigned_by = models.ForeignKey(
        "accounts.User",
        null=True,
        blank=True,
        on_delete=models.SET_NULL,
        related_name="created_allocations",
    )
    department = models.ForeignKey(
        "laboratory.Department",
        null=True,
        blank=True,
        on_delete=models.SET_NULL,
        related_name="test_allocations",
    )

    status = models.CharField(
        max_length=15, choices=STATUS_CHOICES, default=STATUS_PENDING, db_index=True
    )
    priority = models.CharField(max_length=10, choices=PRIORITY_CHOICES, default="routine")

    assigned_at = models.DateTimeField(null=True, blank=True)
    started_at = models.DateTimeField(null=True, blank=True)
    completed_at = models.DateTimeField(null=True, blank=True)

    notes = models.TextField(blank=True)

    class Meta:
        db_table = "test_allocations"
        indexes = [
            models.Index(fields=["laboratory", "status"]),
            models.Index(fields=["assigned_to", "status"]),
            models.Index(fields=["test_order"]),
        ]

    def __str__(self):
        technician = self.assigned_to.full_name if self.assigned_to_id else "Unassigned"
        return f"Allocation {self.id} → {technician} [{self.status}]"
