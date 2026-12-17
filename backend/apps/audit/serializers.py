"""
LabTrack Audit Serializers
"""

from rest_framework import serializers

from .models import AuditLog


class AuditLogSerializer(serializers.ModelSerializer):
    """Read-only serializer for AuditLog entries."""

    actor_name = serializers.SerializerMethodField(read_only=True)
    status_display = serializers.CharField(source="get_status_display", read_only=True)

    class Meta:
        model = AuditLog
        fields = [
            "id",
            "actor",
            "actor_name",
            "actor_email",
            "action",
            "resource_type",
            "resource_id",
            "resource_description",
            "changes",
            "ip_address",
            "user_agent",
            "status",
            "status_display",
            "failure_reason",
            "created_at",
            "laboratory",
        ]
        read_only_fields = fields

    def get_actor_name(self, obj):
        return obj.actor.full_name if obj.actor_id else None
