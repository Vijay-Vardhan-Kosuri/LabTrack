"""
LabTrack Quality Control Serializers
"""

from rest_framework import serializers

from .models import ControlMaterial, QCRecord, QCRule


class ControlMaterialSerializer(serializers.ModelSerializer):
    is_expired = serializers.BooleanField(read_only=True)
    level_display = serializers.CharField(source="get_level_display", read_only=True)

    class Meta:
        model = ControlMaterial
        fields = [
            "id",
            "laboratory",
            "name",
            "lot_number",
            "manufacturer",
            "expiry_date",
            "is_expired",
            "level",
            "level_display",
            "target_mean",
            "target_sd",
            "unit",
            "is_active",
            "created_at",
            "updated_at",
        ]
        read_only_fields = ["id", "is_expired", "created_at", "updated_at"]


class QCRecordSerializer(serializers.ModelSerializer):
    performed_by_name = serializers.SerializerMethodField(read_only=True)
    status_display = serializers.CharField(source="get_status_display", read_only=True)

    class Meta:
        model = QCRecord
        fields = [
            "id",
            "laboratory",
            "test",
            "equipment",
            "control_material",
            "performed_by",
            "performed_by_name",
            "performed_at",
            "observed_value",
            "passed",
            "deviation_from_mean",
            "notes",
            "corrective_action",
            "status",
            "status_display",
            "created_at",
            "updated_at",
        ]
        read_only_fields = ["id", "passed", "deviation_from_mean", "created_at", "updated_at"]

    def get_performed_by_name(self, obj):
        return obj.performed_by.full_name if obj.performed_by_id else None

    def validate(self, attrs):
        """Auto-compute pass/fail and deviation when creating a record."""
        control_material = attrs.get("control_material")
        observed_value = attrs.get("observed_value")

        if control_material and observed_value is not None:
            mean = control_material.target_mean
            sd = control_material.target_sd

            # 1-3s Westgard rejection rule: fail if |z| > 3
            if sd and sd != 0:
                z_score = abs((observed_value - mean) / sd)
                attrs["passed"] = z_score <= 3
                attrs["deviation_from_mean"] = (observed_value - mean) / sd
            else:
                attrs["passed"] = True
                attrs["deviation_from_mean"] = None

        return attrs


class QCRuleSerializer(serializers.ModelSerializer):
    class Meta:
        model = QCRule
        fields = [
            "id",
            "laboratory",
            "test",
            "name",
            "rule_type",
            "threshold_value",
            "is_active",
            "description",
            "created_at",
            "updated_at",
        ]
        read_only_fields = ["id", "created_at", "updated_at"]
