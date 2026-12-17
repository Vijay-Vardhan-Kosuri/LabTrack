"""Unit tests for Notification mark_as_read method."""
import pytest
from apps.notifications.models import Notification


@pytest.mark.django_db
class TestNotificationMarkRead:
    def test_mark_as_read_sets_timestamp(self, patient_user):
        n = Notification.objects.create(
            recipient=patient_user,
            notification_type="general",
            title="Notice",
            message="Test message",
        )
        assert n.read_at is None
        n.mark_as_read()
        assert n.is_read is True
        assert n.read_at is not None
