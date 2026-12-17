"""API tests for Analytics dashboard endpoints."""
import pytest


@pytest.mark.django_db
class TestAnalyticsAPI:
    def test_lab_admin_can_fetch_lab_dashboard(self, auth_client_factory, lab_admin_user):
        client = auth_client_factory(lab_admin_user)
        resp = client.get("/api/v1/analytics/lab/")
        assert resp.status_code == 200

    def test_super_admin_can_fetch_super_dashboard(self, auth_client_factory, super_admin_user):
        client = auth_client_factory(super_admin_user)
        resp = client.get("/api/v1/analytics/super-admin/")
        assert resp.status_code == 200
