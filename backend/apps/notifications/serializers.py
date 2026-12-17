"""
LabTrack Notifications Serializers
"""

from rest_framework import serializers

from .models import Notification, NotificationDelivery


class NotificationDeliverySerializer(serializers.ModelSerializer):
    channel_display = serializers.CharField(source="get_channel_display", read_only=True)
    status_display = serializers.CharField(source="get_status_display", read_only=True)

    class Meta:
        model = NotificationDelivery
        fields = [
            "id",
            "notification",
            "channel",
            "channel_display",
            "status",
            "status_display",
            "sent_at",
            "delivered_at",
            "failed_at",
            "retry_count",
            "error_message",
            "created_at",
            "updated_at",
        ]
        read_only_fields = fields


class NotificationSerializer(serializers.ModelSerializer):
    deliveries = NotificationDeliverySerializer(many=True, read_only=True)
    notification_type_display = serializers.CharField(source="get_notification_type_display", read_only=True)

    class Meta:
        model = Notification
        fields = [
            "id",
            "recipient",
            "laboratory",
            "notification_type",
            "notification_type_display",
            "title",
            "message",
            "is_read",
            "read_at",
            "reference_type",
            "reference_id",
            "deliveries",
            "created_at",
            "updated_at",
        ]
        read_only_fields = ["id", "is_read", "read_at", "created_at", "updated_at"]
