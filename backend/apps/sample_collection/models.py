"""
LabTrack Sample Collection Models
Tracks specimen collection from patients through receipt and acceptance.
"""
import uuid
from django.db import models
from django.utils import timezone
from apps.core.models import UUIDTimestampedModel


class Sample(UUIDTimestampedModel):
    """A biological specimen collected from a patient for diagnostic testing."""

    # --- Status constants ---
    STATUS_COLLECTION_REQUESTED = "collection_requested"
    STATUS_COLLECTION_ASSIGNED = "collection_assigned"
    STATUS_COLLECTED = "collected"
    STATUS_RECEIVED = "received"
    STATUS_ACCEPTED = "accepted"
    STATUS_REJECTED = "rejected"
    STATUS_RECOLLECTION_REQUIRED = "recollection_required"
    STATUS_PROCESSING = "processing"
    STATUS_COMPLETED = "completed"
    STATUS_ARCHIVED = "archived"

    STATUS_CHOICES = [
        (STATUS_COLLECTION_REQUESTED, "Collection Requested"),
        (STATUS_COLLECTION_ASSIGNED, "Collection Assigned"),
        (STATUS_COLLECTED, "Collected"),
        (STATUS_RECEIVED, "Received"),
        (STATUS_ACCEPTED, "Accepted"),
        (STATUS_REJECTED, "Rejected"),
        (STATUS_RECOLLECTION_REQUIRED, "Recollection Required"),
        (STATUS_PROCESSING, "Processing"),
        (STATUS_COMPLETED, "Completed"),
        (STATUS_ARCHIVED, "Archived"),
    ]

    SAMPLE_TYPE_CHOICES = [
        ("blood", "Blood"),
        ("serum", "Serum"),
        ("plasma", "Plasma"),
        ("urine", "Urine"),
        ("stool", "Stool"),
        ("swab", "Swab"),
        ("csf", "CSF"),
        ("sputum", "Sputum"),
        ("tissue", "Tissue"),
        ("other", "Other"),
    ]

    PRIORITY_CHOICES = [
        ("routine", "Routine"),
        ("urgent", "Urgent"),
        ("stat", "STAT"),
    ]

    COLLECTION_LOCATION_CHOICES = [
        ("lab", "Laboratory"),
        ("home", "Home"),
        ("hospital", "Hospital"),
    ]

    # Identification
    sample_id = models.CharField(max_length=30, unique=True, db_index=True)
    barcode = models.CharField(max_length=100, unique=True, null=True, blank=True)
    qr_code = models.CharField(max_length=200, null=True, blank=True)

    # Relations
    laboratory = models.ForeignKey(
        "laboratory.Laboratory", on_delete=models.PROTECT, related_name="samples"
    )
    test_order = models.ForeignKey(
        "test_catalog.TestOrder", on_delete=models.PROTECT, related_name="samples"
    )
    patient = models.ForeignKey(
        "patients.Patient", on_delete=models.PROTECT, related_name="samples"
    )
    requested_test = models.ForeignKey(
        "test_catalog.DiagnosticTest",
        null=True,
        blank=True,
        on_delete=models.SET_NULL,
        related_name="samples",
    )

    # Specimen details
    sample_type = models.CharField(max_length=20, choices=SAMPLE_TYPE_CHOICES)
    container_type = models.CharField(max_length=100, blank=True)
    volume_ml = models.DecimalField(max_digits=6, decimal_places=2, null=True, blank=True)

    # Workflow
    status = models.CharField(
        max_length=30, choices=STATUS_CHOICES, default=STATUS_COLLECTION_REQUESTED, db_index=True
    )
    priority = models.CharField(max_length=10, choices=PRIORITY_CHOICES, default="routine")
    collection_location = models.CharField(
        max_length=20, choices=COLLECTION_LOCATION_CHOICES, default="lab"
    )

    # Collection
    collected_by = models.ForeignKey(
        "accounts.User",
        null=True,
        blank=True,
        on_delete=models.SET_NULL,
        related_name="collected_samples",
    )
    collected_at = models.DateTimeField(null=True, blank=True)
    collection_notes = models.TextField(blank=True)

    # Receipt
    received_by = models.ForeignKey(
        "accounts.User",
        null=True,
        blank=True,
        on_delete=models.SET_NULL,
        related_name="received_samples",
    )
    received_at = models.DateTimeField(null=True, blank=True)

    # Acceptance
    accepted_by = models.ForeignKey(
        "accounts.User",
        null=True,
        blank=True,
        on_delete=models.SET_NULL,
        related_name="accepted_samples",
    )
    accepted_at = models.DateTimeField(null=True, blank=True)

    class Meta:
        db_table = "samples"
        indexes = [
            models.Index(fields=["laboratory", "status"]),
            models.Index(fields=["patient", "-created_at"]),
            models.Index(fields=["sample_id"]),
            models.Index(fields=["barcode"]),
            models.Index(fields=["test_order"]),
        ]

    def __str__(self):
        return f"{self.sample_id} [{self.get_status_display()}]"

    def generate_sample_id(self):
        """Generate a unique sample ID in the format SMP-YYYYMMDD-XXXXXX."""
        date_str = timezone.now().strftime("%Y%m%d")
        short_uuid = str(uuid.uuid4()).replace("-", "")[:6].upper()
        return f"SMP-{date_str}-{short_uuid}"


class SampleRejection(UUIDTimestampedModel):
    """Records the reason a sample was rejected at the lab."""

    REJECTION_REASON_CHOICES = [
        ("insufficient_volume", "Insufficient Volume"),
        ("hemolyzed", "Hemolyzed Sample"),
        ("clotted", "Clotted Sample"),
        ("wrong_container", "Wrong Container"),
        ("mislabeled", "Mislabeled"),
        ("delayed", "Sample Delayed"),
        ("other", "Other"),
    ]

    sample = models.ForeignKey(Sample, on_delete=models.CASCADE, related_name="rejections")
    rejected_by = models.ForeignKey(
        "accounts.User", on_delete=models.PROTECT, related_name="rejected_samples"
    )
    rejection_reason = models.CharField(max_length=30, choices=REJECTION_REASON_CHOICES)
    rejection_notes = models.TextField(blank=True)
    rejected_at = models.DateTimeField(default=timezone.now)
    recollection_required = models.BooleanField(default=True)

    class Meta:
        db_table = "sample_rejections"
        ordering = ["-rejected_at"]

    def __str__(self):
        return f"Rejection of {self.sample.sample_id} - {self.get_rejection_reason_display()}"


class SampleLabel(UUIDTimestampedModel):
    """Label data generated for a sample (barcode / QR)."""

    sample = models.OneToOneField(Sample, on_delete=models.CASCADE, related_name="label")
    barcode_data = models.TextField()
    label_data = models.JSONField(default=dict)
    printed_at = models.DateTimeField(null=True, blank=True)
    printed_by = models.ForeignKey(
        "accounts.User",
        null=True,
        blank=True,
        on_delete=models.SET_NULL,
        related_name="printed_labels",
    )
    print_count = models.PositiveIntegerField(default=0)

    class Meta:
        db_table = "sample_labels"

    def __str__(self):
        return f"Label for {self.sample.sample_id}"
