"""API tests for Notifications endpoints."""
import pytest
from apps.notifications.models import Notification


@pytest.mark.django_db
class TestNotificationsAPI:
    def test_user_lists_and_marks_notification_read(self, auth_client_factory, patient_user):
        n = Notification.objects.create(
            recipient=patient_user,
            notification_type="report_ready",
            title="Report Available",
            message="Download your report.",
        )
        client = auth_client_factory(patient_user)
        list_resp = client.get("/api/v1/notifications/")
        assert list_resp.status_code == 200
        read_resp = client.post(f"/api/v1/notifications/{n.id}/mark_read/", {}, format="json")
        assert read_resp.status_code == 200
        n.refresh_from_db()
        assert n.is_read is True
