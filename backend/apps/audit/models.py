"""
LabTrack Audit Models
Immutable audit log for all significant system actions.
"""

from django.db import models
from django.utils import timezone

from apps.core.models import UUIDModel


class AuditLog(UUIDModel):
    """
    An immutable record of a system action.
    Records are append-only; updates and deletes are blocked.
    """

    STATUS_SUCCESS = "success"
    STATUS_FAILURE = "failure"

    STATUS_CHOICES = [
        (STATUS_SUCCESS, "Success"),
        (STATUS_FAILURE, "Failure"),
    ]

    actor = models.ForeignKey(
        "accounts.User",
        null=True,
        blank=True,
        on_delete=models.SET_NULL,
        related_name="audit_logs",
    )
    actor_email = models.CharField(max_length=254, blank=True)
    action = models.CharField(max_length=100, db_index=True)
    resource_type = models.CharField(max_length=100, db_index=True)
    resource_id = models.CharField(max_length=100, blank=True)
    resource_description = models.CharField(max_length=500, blank=True)
    changes = models.JSONField(default=dict, blank=True)
    ip_address = models.GenericIPAddressField(null=True, blank=True)
    user_agent = models.TextField(blank=True)
    status = models.CharField(max_length=10, choices=STATUS_CHOICES, default=STATUS_SUCCESS)
    failure_reason = models.TextField(blank=True)
    created_at = models.DateTimeField(default=timezone.now, db_index=True)
    laboratory = models.ForeignKey(
        "laboratory.Laboratory",
        null=True,
        blank=True,
        on_delete=models.SET_NULL,
        related_name="audit_logs",
    )

    class Meta:
        db_table = "audit_logs"
        ordering = ["-created_at"]
        indexes = [
            models.Index(fields=["actor", "-created_at"]),
            models.Index(fields=["action", "-created_at"]),
            models.Index(fields=["resource_type", "resource_id"]),
            models.Index(fields=["laboratory", "-created_at"]),
        ]

    def __str__(self):
        return f"{self.action} by {self.actor_email} at {self.created_at:%Y-%m-%d %H:%M}"

    # ------------------------------------------------------------------ #
    #  Immutability enforcement                                             #
    # ------------------------------------------------------------------ #

    def save(self, *args, **kwargs):
        if not self._state.adding:
            raise ValueError("AuditLog records are immutable and cannot be updated.")
        super().save(*args, **kwargs)

    def delete(self, *args, **kwargs):
        raise ValueError("AuditLog records cannot be deleted.")
