"""
LabTrack Laboratory Models
Represents a diagnostic laboratory and its configurations.
"""
from django.db import models
from apps.core.models import UUIDTimestampedModel, FullBaseModel


class Laboratory(UUIDTimestampedModel):
    """A diagnostic laboratory registered in the system."""
    name = models.CharField(max_length=200)
    code = models.CharField(max_length=20, unique=True)
    registration_number = models.CharField(max_length=100, blank=True)

    # Contact
    email = models.EmailField()
    phone = models.CharField(max_length=20)
    alternate_phone = models.CharField(max_length=20, blank=True)
    website = models.URLField(blank=True)

    # Address
    address_line1 = models.CharField(max_length=200)
    address_line2 = models.CharField(max_length=200, blank=True)
    city = models.CharField(max_length=100)
    state = models.CharField(max_length=100)
    pincode = models.CharField(max_length=10)
    country = models.CharField(max_length=50, default="India")

    # Branding
    logo = models.ImageField(upload_to="laboratory/logos/", null=True, blank=True)
    report_header = models.TextField(blank=True)
    report_footer = models.TextField(blank=True)

    # Configuration
    is_active = models.BooleanField(default=True)
    timezone = models.CharField(max_length=50, default="Asia/Kolkata")

    # Accreditation
    accreditation_body = models.CharField(max_length=100, blank=True)
    accreditation_number = models.CharField(max_length=100, blank=True)
    accreditation_valid_until = models.DateField(null=True, blank=True)

    class Meta:
        db_table = "laboratories"
        verbose_name_plural = "laboratories"
        indexes = [
            models.Index(fields=["code"]),
            models.Index(fields=["is_active"]),
        ]

    def __str__(self):
        return f"{self.name} ({self.code})"


class LaboratoryMembership(UUIDTimestampedModel):
    """Associates a user with a laboratory."""
    user = models.ForeignKey(
        "accounts.User", on_delete=models.CASCADE, related_name="laboratory_memberships"
    )
    laboratory = models.ForeignKey(Laboratory, on_delete=models.CASCADE, related_name="memberships")
    is_active = models.BooleanField(default=True)
    joined_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = "laboratory_memberships"
        unique_together = [("user", "laboratory")]


class LaboratorySettings(UUIDTimestampedModel):
    """Key-value settings store for a laboratory."""
    laboratory = models.ForeignKey(Laboratory, on_delete=models.CASCADE, related_name="settings")
    key = models.CharField(max_length=100)
    value = models.TextField()
    description = models.CharField(max_length=255, blank=True)
    is_encrypted = models.BooleanField(default=False)

    class Meta:
        db_table = "laboratory_settings"
        unique_together = [("laboratory", "key")]

    def __str__(self):
        return f"{self.laboratory.code} :: {self.key}"


class Department(UUIDTimestampedModel):
    """A department within a laboratory (e.g., Hematology, Biochemistry)."""
    laboratory = models.ForeignKey(Laboratory, on_delete=models.CASCADE, related_name="departments")
    name = models.CharField(max_length=100)
    code = models.CharField(max_length=20)
    description = models.TextField(blank=True)
    head = models.ForeignKey(
        "accounts.User", null=True, blank=True, on_delete=models.SET_NULL, related_name="headed_departments"
    )
    is_active = models.BooleanField(default=True)

    class Meta:
        db_table = "laboratory_departments"
        unique_together = [("laboratory", "code")]

    def __str__(self):
        return f"{self.laboratory.code} - {self.name}"
