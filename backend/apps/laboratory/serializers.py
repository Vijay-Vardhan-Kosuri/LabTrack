"""
LabTrack Laboratory Serializers
"""

from rest_framework import serializers

from .models import Department, Laboratory, LaboratorySettings


class LaboratorySerializer(serializers.ModelSerializer):
    class Meta:
        model = Laboratory
        fields = [
            "id",
            "name",
            "code",
            "registration_number",
            "email",
            "phone",
            "alternate_phone",
            "website",
            "address_line1",
            "address_line2",
            "city",
            "state",
            "pincode",
            "country",
            "logo",
            "report_header",
            "report_footer",
            "is_active",
            "timezone",
            "accreditation_body",
            "accreditation_number",
            "accreditation_valid_until",
            "created_at",
            "updated_at",
        ]
        read_only_fields = ["id", "created_at", "updated_at"]


class LaboratoryListSerializer(serializers.ModelSerializer):
    class Meta:
        model = Laboratory
        fields = ["id", "name", "code", "city", "state", "is_active", "created_at"]


class LaboratorySettingsSerializer(serializers.ModelSerializer):
    class Meta:
        model = LaboratorySettings
        fields = ["id", "key", "value", "description"]


class DepartmentSerializer(serializers.ModelSerializer):
    head_name = serializers.CharField(source="head.full_name", read_only=True, default=None)

    class Meta:
        model = Department
        fields = ["id", "laboratory", "name", "code", "description", "head", "head_name", "is_active"]
        read_only_fields = ["id"]
