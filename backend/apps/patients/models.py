"""
LabTrack Patient Models
"""
from django.db import models
from django.utils import timezone
from apps.core.models import UUIDTimestampedModel, FullBaseModel


class Patient(UUIDTimestampedModel):
    """Core patient demographic record."""
    GENDER_MALE = "male"
    GENDER_FEMALE = "female"
    GENDER_OTHER = "other"
    GENDER_CHOICES = [
        (GENDER_MALE, "Male"),
        (GENDER_FEMALE, "Female"),
        (GENDER_OTHER, "Other"),
    ]

    BLOOD_GROUP_CHOICES = [
        ("A+", "A+"), ("A-", "A-"),
        ("B+", "B+"), ("B-", "B-"),
        ("AB+", "AB+"), ("AB-", "AB-"),
        ("O+", "O+"), ("O-", "O-"),
        ("unknown", "Unknown"),
    ]

    # Identification
    patient_id = models.CharField(max_length=30, unique=True, db_index=True)
    laboratory = models.ForeignKey(
        "laboratory.Laboratory", on_delete=models.PROTECT, related_name="patients"
    )
    user = models.OneToOneField(
        "accounts.User", null=True, blank=True, on_delete=models.SET_NULL, related_name="patient_profile"
    )
    registered_by = models.ForeignKey(
        "accounts.User", null=True, on_delete=models.SET_NULL, related_name="registered_patients"
    )

    # Demographics
    first_name = models.CharField(max_length=100)
    last_name = models.CharField(max_length=100)
    date_of_birth = models.DateField()
    gender = models.CharField(max_length=10, choices=GENDER_CHOICES)
    blood_group = models.CharField(max_length=10, choices=BLOOD_GROUP_CHOICES, default="unknown")

    # Contact
    phone = models.CharField(max_length=20)
    alternate_phone = models.CharField(max_length=20, blank=True)
    email = models.EmailField(blank=True)

    # Address
    address_line1 = models.CharField(max_length=200, blank=True)
    address_line2 = models.CharField(max_length=200, blank=True)
    city = models.CharField(max_length=100, blank=True)
    state = models.CharField(max_length=100, blank=True)
    pincode = models.CharField(max_length=10, blank=True)

    # Emergency contact
    emergency_contact_name = models.CharField(max_length=100, blank=True)
    emergency_contact_phone = models.CharField(max_length=20, blank=True)
    emergency_contact_relation = models.CharField(max_length=50, blank=True)

    # Status
    is_active = models.BooleanField(default=True)
    notes = models.TextField(blank=True)

    class Meta:
        db_table = "patients"
        indexes = [
            models.Index(fields=["patient_id"]),
            models.Index(fields=["phone"]),
            models.Index(fields=["last_name", "first_name"]),
            models.Index(fields=["laboratory", "is_active"]),
        ]

    def __str__(self):
        return f"{self.full_name} ({self.patient_id})"

    @property
    def full_name(self):
        return f"{self.first_name} {self.last_name}".strip()

    @property
    def age(self):
        from apps.core.utils import calculate_age
        return calculate_age(self.date_of_birth)


class PatientMedicalInformation(UUIDTimestampedModel):
    """Medical history and clinical details for a patient."""
    patient = models.OneToOneField(Patient, on_delete=models.CASCADE, related_name="medical_info")
    allergies = models.TextField(blank=True)
    chronic_conditions = models.TextField(blank=True)
    current_medications = models.TextField(blank=True)
    past_surgeries = models.TextField(blank=True)
    family_history = models.TextField(blank=True)
    smoking_status = models.CharField(
        max_length=20,
        choices=[("never", "Never"), ("former", "Former"), ("current", "Current")],
        default="never",
    )
    alcohol_consumption = models.CharField(
        max_length=20,
        choices=[("none", "None"), ("occasional", "Occasional"), ("regular", "Regular")],
        default="none",
    )
    notes = models.TextField(blank=True)
    last_updated_by = models.ForeignKey(
        "accounts.User", null=True, on_delete=models.SET_NULL, related_name="updated_medical_records"
    )

    class Meta:
        db_table = "patient_medical_information"


class Doctor(UUIDTimestampedModel):
    """Referring doctor information."""
    laboratory = models.ForeignKey(
        "laboratory.Laboratory", on_delete=models.CASCADE, related_name="doctors"
    )
    name = models.CharField(max_length=150)
    specialization = models.CharField(max_length=100, blank=True)
    phone = models.CharField(max_length=20, blank=True)
    email = models.EmailField(blank=True)
    registration_number = models.CharField(max_length=50, blank=True)
    clinic_name = models.CharField(max_length=200, blank=True)
    clinic_address = models.TextField(blank=True)
    is_active = models.BooleanField(default=True)

    class Meta:
        db_table = "doctors"
        indexes = [
            models.Index(fields=["laboratory", "is_active"]),
            models.Index(fields=["name"]),
        ]

    def __str__(self):
        return f"Dr. {self.name}"
