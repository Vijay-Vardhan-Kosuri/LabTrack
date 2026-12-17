"""
LabTrack Sample Tracking Serializers
"""

from rest_framework import serializers

from .models import SampleTrackingEvent


class SampleTrackingEventSerializer(serializers.ModelSerializer):
    """Full representation of a SampleTrackingEvent."""

    performed_by_name = serializers.SerializerMethodField(read_only=True)
    event_type_display = serializers.CharField(source="get_event_type_display", read_only=True)

    class Meta:
        model = SampleTrackingEvent
        fields = [
            "id",
            "sample",
            "event_type",
            "event_type_display",
            "from_status",
            "to_status",
            "performed_by",
            "performed_by_name",
            "location",
            "notes",
            "event_at",
            "metadata",
        ]
        read_only_fields = fields  # Tracking events are read-only via API

    def get_performed_by_name(self, obj):
        return obj.performed_by.full_name if obj.performed_by_id else None
