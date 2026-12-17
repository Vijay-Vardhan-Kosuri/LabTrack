"""
LabTrack Patient Serializers
"""

from rest_framework import serializers

from apps.core.utils import generate_patient_id

from .models import Doctor, Patient, PatientMedicalInformation


class PatientMedicalInfoSerializer(serializers.ModelSerializer):
    class Meta:
        model = PatientMedicalInformation
        fields = [
            "id",
            "allergies",
            "chronic_conditions",
            "current_medications",
            "past_surgeries",
            "family_history",
            "smoking_status",
            "alcohol_consumption",
            "notes",
        ]


class PatientSerializer(serializers.ModelSerializer):
    """Full patient serializer for create/update."""

    age = serializers.IntegerField(read_only=True)
    full_name = serializers.CharField(read_only=True)

    class Meta:
        model = Patient
        fields = [
            "id",
            "patient_id",
            "laboratory",
            "first_name",
            "last_name",
            "full_name",
            "date_of_birth",
            "age",
            "gender",
            "blood_group",
            "phone",
            "alternate_phone",
            "email",
            "address_line1",
            "address_line2",
            "city",
            "state",
            "pincode",
            "emergency_contact_name",
            "emergency_contact_phone",
            "emergency_contact_relation",
            "is_active",
            "notes",
            "created_at",
            "updated_at",
        ]
        read_only_fields = ["id", "patient_id", "created_at", "updated_at"]

    def create(self, validated_data):
        validated_data["patient_id"] = generate_patient_id()
        validated_data["registered_by"] = self.context["request"].user
        return super().create(validated_data)


class PatientListSerializer(serializers.ModelSerializer):
    """Minimal serializer for patient list views."""

    full_name = serializers.CharField(read_only=True)
    age = serializers.IntegerField(read_only=True)

    class Meta:
        model = Patient
        fields = [
            "id",
            "patient_id",
            "full_name",
            "age",
            "gender",
            "phone",
            "email",
            "is_active",
            "created_at",
        ]


class PatientDetailSerializer(serializers.ModelSerializer):
    """Full serializer with nested medical info."""

    age = serializers.IntegerField(read_only=True)
    full_name = serializers.CharField(read_only=True)
    medical_info = PatientMedicalInfoSerializer(read_only=True)
    registered_by_name = serializers.CharField(source="registered_by.full_name", read_only=True, default=None)

    class Meta:
        model = Patient
        fields = [
            "id",
            "patient_id",
            "laboratory",
            "first_name",
            "last_name",
            "full_name",
            "date_of_birth",
            "age",
            "gender",
            "blood_group",
            "phone",
            "alternate_phone",
            "email",
            "address_line1",
            "address_line2",
            "city",
            "state",
            "pincode",
            "emergency_contact_name",
            "emergency_contact_phone",
            "emergency_contact_relation",
            "is_active",
            "notes",
            "medical_info",
            "registered_by_name",
            "created_at",
            "updated_at",
        ]


class DoctorSerializer(serializers.ModelSerializer):
    class Meta:
        model = Doctor
        fields = [
            "id",
            "laboratory",
            "name",
            "specialization",
            "phone",
            "email",
            "registration_number",
            "clinic_name",
            "clinic_address",
            "is_active",
        ]
        read_only_fields = ["id"]


class DuplicatePatientCheckSerializer(serializers.Serializer):
    """Check for potential duplicate patient records."""

    first_name = serializers.CharField()
    last_name = serializers.CharField()
    date_of_birth = serializers.DateField()
    phone = serializers.CharField(required=False, allow_blank=True)
    laboratory_id = serializers.UUIDField()
