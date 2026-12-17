"""
LabTrack Test Allocation Serializers
"""

from rest_framework import serializers

from .models import TestAllocation


class TestAllocationSerializer(serializers.ModelSerializer):
    """Full representation of a TestAllocation."""

    assigned_to_name = serializers.SerializerMethodField(read_only=True)
    assigned_by_name = serializers.SerializerMethodField(read_only=True)
    status_display = serializers.CharField(source="get_status_display", read_only=True)

    class Meta:
        model = TestAllocation
        fields = [
            "id",
            "laboratory",
            "test_order",
            "test_order_item",
            "sample",
            "assigned_to",
            "assigned_to_name",
            "assigned_by",
            "assigned_by_name",
            "department",
            "status",
            "status_display",
            "priority",
            "assigned_at",
            "started_at",
            "completed_at",
            "notes",
            "created_at",
            "updated_at",
        ]
        read_only_fields = [
            "id",
            "assigned_at",
            "started_at",
            "completed_at",
            "created_at",
            "updated_at",
        ]

    def get_assigned_to_name(self, obj):
        return obj.assigned_to.full_name if obj.assigned_to_id else None

    def get_assigned_by_name(self, obj):
        return obj.assigned_by.full_name if obj.assigned_by_id else None


class TestAllocationListSerializer(serializers.ModelSerializer):
    """Minimal TestAllocation representation for list views."""

    assigned_to_name = serializers.SerializerMethodField(read_only=True)
    status_display = serializers.CharField(source="get_status_display", read_only=True)

    class Meta:
        model = TestAllocation
        fields = [
            "id",
            "test_order",
            "sample",
            "assigned_to",
            "assigned_to_name",
            "status",
            "status_display",
            "priority",
            "created_at",
        ]

    def get_assigned_to_name(self, obj):
        return obj.assigned_to.full_name if obj.assigned_to_id else None


class AssignTechnicianSerializer(serializers.Serializer):
    """Input for assigning a technician to an allocation."""

    user_id = serializers.UUIDField()
    notes = serializers.CharField(required=False, allow_blank=True, default="")
