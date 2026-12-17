"""Unit tests for Notification and NotificationDelivery models."""
import pytest
from apps.notifications.models import Notification, NotificationDelivery


@pytest.mark.django_db
class TestNotificationModels:
    def test_notification_and_delivery(self, patient_user):
        notif = Notification.objects.create(
            recipient=patient_user,
            notification_type="report_ready",
            title="Report Ready",
            message="Your diagnostic report is ready for download.",
        )
        delivery = NotificationDelivery.objects.create(
            notification=notif,
            channel="email",
            status="pending",
        )
        assert not notif.is_read
        assert delivery.status == "pending"
