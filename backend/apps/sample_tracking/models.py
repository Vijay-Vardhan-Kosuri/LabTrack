"""
LabTrack Sample Tracking Models
Provides an immutable event log for every status transition a sample goes through.
"""

from django.db import models
from django.utils import timezone

from apps.core.models import UUIDTimestampedModel


class SampleTrackingEvent(UUIDTimestampedModel):
    """An immutable audit record of a single sample lifecycle event."""

    EVENT_TYPE_CHOICES = [
        # Status transitions
        ("collection_requested", "Collection Requested"),
        ("collection_assigned", "Collection Assigned"),
        ("collected", "Collected"),
        ("received", "Received"),
        ("accepted", "Accepted"),
        ("rejected", "Rejected"),
        ("recollection_required", "Recollection Required"),
        ("processing", "Processing"),
        ("completed", "Completed"),
        ("archived", "Archived"),
        # Label events
        ("label_printed", "Label Printed"),
        ("label_reprinted", "Label Reprinted"),
        # Transfer
        ("transferred", "Transferred"),
    ]

    sample = models.ForeignKey(
        "sample_collection.Sample",
        on_delete=models.CASCADE,
        related_name="tracking_events",
    )
    event_type = models.CharField(max_length=30, choices=EVENT_TYPE_CHOICES, db_index=True)
    from_status = models.CharField(max_length=30, blank=True)
    to_status = models.CharField(max_length=30, blank=True)
    performed_by = models.ForeignKey(
        "accounts.User",
        on_delete=models.PROTECT,
        related_name="sample_tracking_events",
    )
    location = models.CharField(max_length=200, blank=True)
    notes = models.TextField(blank=True)
    event_at = models.DateTimeField(default=timezone.now, db_index=True)
    metadata = models.JSONField(default=dict, blank=True)

    class Meta:
        db_table = "sample_tracking_events"
        ordering = ["-event_at"]
        indexes = [
            models.Index(fields=["sample", "-event_at"]),
            models.Index(fields=["event_type"]),
        ]

    def __str__(self):
        return f"{self.sample.sample_id} → {self.event_type} at {self.event_at:%Y-%m-%d %H:%M}"

    # Prevent accidental modification of the audit trail
    def save(self, *args, **kwargs):
        if not self._state.adding:
            raise ValueError("SampleTrackingEvent records are immutable and cannot be updated.")
        super().save(*args, **kwargs)

    def delete(self, *args, **kwargs):
        raise ValueError("SampleTrackingEvent records cannot be deleted.")
