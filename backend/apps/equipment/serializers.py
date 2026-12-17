"""
LabTrack Equipment Serializers
"""

from rest_framework import serializers

from .models import Equipment, EquipmentCalibration, EquipmentMaintenance


class EquipmentSerializer(serializers.ModelSerializer):
    """Full representation of a piece of equipment."""

    status_display = serializers.CharField(source="get_status_display", read_only=True)
    category_display = serializers.CharField(source="get_category_display", read_only=True)
    is_warranty_expired = serializers.SerializerMethodField(read_only=True)

    class Meta:
        model = Equipment
        fields = [
            "id",
            "laboratory",
            "department",
            "name",
            "equipment_code",
            "category",
            "category_display",
            "manufacturer",
            "model_number",
            "serial_number",
            "installation_date",
            "warranty_expiry",
            "is_warranty_expired",
            "status",
            "status_display",
            "location",
            "is_active",
            "created_at",
            "updated_at",
        ]
        read_only_fields = ["id", "created_at", "updated_at"]

    def get_is_warranty_expired(self, obj):
        if obj.warranty_expiry is None:
            return None
        from django.utils import timezone

        return obj.warranty_expiry < timezone.now().date()


class EquipmentMaintenanceSerializer(serializers.ModelSerializer):
    """Full representation of an EquipmentMaintenance record."""

    performed_by_user_name = serializers.SerializerMethodField(read_only=True)
    maintenance_type_display = serializers.CharField(source="get_maintenance_type_display", read_only=True)
    status_display = serializers.CharField(source="get_status_display", read_only=True)

    class Meta:
        model = EquipmentMaintenance
        fields = [
            "id",
            "equipment",
            "maintenance_type",
            "maintenance_type_display",
            "performed_by",
            "performed_by_user",
            "performed_by_user_name",
            "performed_at",
            "next_due_at",
            "description",
            "cost",
            "status",
            "status_display",
            "created_at",
            "updated_at",
        ]
        read_only_fields = ["id", "created_at", "updated_at"]

    def get_performed_by_user_name(self, obj):
        return obj.performed_by_user.full_name if obj.performed_by_user_id else None


class EquipmentCalibrationSerializer(serializers.ModelSerializer):
    """Full representation of an EquipmentCalibration record."""

    result_display = serializers.CharField(source="get_result_display", read_only=True)

    class Meta:
        model = EquipmentCalibration
        fields = [
            "id",
            "equipment",
            "calibrated_by",
            "calibration_date",
            "next_calibration_date",
            "result",
            "result_display",
            "certificate_number",
            "notes",
            "created_at",
            "updated_at",
        ]
        read_only_fields = ["id", "created_at", "updated_at"]
