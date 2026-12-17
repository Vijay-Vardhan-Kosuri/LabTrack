"""
LabTrack Appointments Models
Manages patient appointments with the laboratory.
"""
import uuid
from django.db import models
from django.utils import timezone
from apps.core.models import UUIDTimestampedModel


class Appointment(UUIDTimestampedModel):
    """A patient appointment for laboratory tests."""

    TYPE_WALK_IN = "walk_in"
    TYPE_SCHEDULED = "scheduled"
    TYPE_HOME_COLLECTION = "home_collection"

    TYPE_CHOICES = [
        (TYPE_WALK_IN, "Walk-In"),
        (TYPE_SCHEDULED, "Scheduled"),
        (TYPE_HOME_COLLECTION, "Home Collection"),
    ]

    STATUS_SCHEDULED = "scheduled"
    STATUS_CONFIRMED = "confirmed"
    STATUS_CHECKED_IN = "checked_in"
    STATUS_COMPLETED = "completed"
    STATUS_CANCELLED = "cancelled"
    STATUS_NO_SHOW = "no_show"

    STATUS_CHOICES = [
        (STATUS_SCHEDULED, "Scheduled"),
        (STATUS_CONFIRMED, "Confirmed"),
        (STATUS_CHECKED_IN, "Checked In"),
        (STATUS_COMPLETED, "Completed"),
        (STATUS_CANCELLED, "Cancelled"),
        (STATUS_NO_SHOW, "No Show"),
    ]

    appointment_number = models.CharField(max_length=30, unique=True, db_index=True)
    laboratory = models.ForeignKey(
        "laboratory.Laboratory", on_delete=models.PROTECT, related_name="appointments"
    )
    patient = models.ForeignKey(
        "patients.Patient", on_delete=models.PROTECT, related_name="appointments"
    )
    appointment_type = models.CharField(max_length=20, choices=TYPE_CHOICES, default=TYPE_SCHEDULED)
    status = models.CharField(
        max_length=15, choices=STATUS_CHOICES, default=STATUS_SCHEDULED, db_index=True
    )

    scheduled_date = models.DateField(db_index=True)
    scheduled_time = models.TimeField()
    end_time = models.TimeField(null=True, blank=True)

    reason = models.TextField(blank=True)
    notes = models.TextField(blank=True)

    created_by = models.ForeignKey(
        "accounts.User",
        null=True,
        blank=True,
        on_delete=models.SET_NULL,
        related_name="created_appointments",
    )
    cancelled_by = models.ForeignKey(
        "accounts.User",
        null=True,
        blank=True,
        on_delete=models.SET_NULL,
        related_name="cancelled_appointments",
    )
    cancelled_at = models.DateTimeField(null=True, blank=True)
    cancel_reason = models.TextField(blank=True)
    reminder_sent = models.BooleanField(default=False)

    class Meta:
        db_table = "appointments"
        ordering = ["scheduled_date", "scheduled_time"]
        indexes = [
            models.Index(fields=["laboratory", "scheduled_date"]),
            models.Index(fields=["patient"]),
            models.Index(fields=["status"]),
        ]

    def __str__(self):
        return f"{self.appointment_number} – {self.patient.full_name} on {self.scheduled_date}"

    @staticmethod
    def generate_appointment_number():
        date_str = timezone.now().strftime("%Y%m%d")
        short = uuid.uuid4().hex[:6].upper()
        return f"APT-{date_str}-{short}"
