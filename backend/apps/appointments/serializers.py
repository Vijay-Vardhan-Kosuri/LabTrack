"""
LabTrack Appointments Serializers
"""

from rest_framework import serializers

from .models import Appointment


class AppointmentSerializer(serializers.ModelSerializer):
    """Full representation of an Appointment."""

    patient_name = serializers.SerializerMethodField(read_only=True)
    status_display = serializers.CharField(source="get_status_display", read_only=True)
    appointment_type_display = serializers.CharField(source="get_appointment_type_display", read_only=True)
    created_by_name = serializers.SerializerMethodField(read_only=True)

    class Meta:
        model = Appointment
        fields = [
            "id",
            "appointment_number",
            "laboratory",
            "patient",
            "patient_name",
            "appointment_type",
            "appointment_type_display",
            "status",
            "status_display",
            "scheduled_date",
            "scheduled_time",
            "end_time",
            "reason",
            "notes",
            "created_by",
            "created_by_name",
            "cancelled_by",
            "cancelled_at",
            "cancel_reason",
            "reminder_sent",
            "created_at",
            "updated_at",
        ]
        read_only_fields = [
            "id",
            "appointment_number",
            "status",
            "cancelled_by",
            "cancelled_at",
            "created_at",
            "updated_at",
        ]

    def get_patient_name(self, obj):
        return obj.patient.full_name if obj.patient_id else None

    def get_created_by_name(self, obj):
        return obj.created_by.full_name if obj.created_by_id else None


class AppointmentListSerializer(serializers.ModelSerializer):
    """Minimal Appointment for list views."""

    patient_name = serializers.SerializerMethodField(read_only=True)
    status_display = serializers.CharField(source="get_status_display", read_only=True)

    class Meta:
        model = Appointment
        fields = [
            "id",
            "appointment_number",
            "patient_name",
            "scheduled_date",
            "scheduled_time",
            "appointment_type",
            "status",
            "status_display",
        ]

    def get_patient_name(self, obj):
        return obj.patient.full_name if obj.patient_id else None


class AppointmentCreateSerializer(serializers.ModelSerializer):
    """Input for creating a new appointment."""

    class Meta:
        model = Appointment
        fields = [
            "id",
            "laboratory",
            "patient",
            "appointment_type",
            "scheduled_date",
            "scheduled_time",
            "end_time",
            "reason",
            "notes",
        ]
        read_only_fields = ["id"]
