"""API tests for authentication endpoints."""
import pytest


@pytest.mark.django_db
class TestAuthAPI:
    def test_login_and_me_endpoint(self, api_client, receptionist_user):
        resp = api_client.post(
            "/api/v1/auth/login/",
            {"email": receptionist_user.email, "password": "TestPassword@123!"},
            format="json",
        )
        assert resp.status_code == 200
        data = resp.json()
        assert data["success"] is True
        access = data["data"]["access"]

        api_client.credentials(HTTP_AUTHORIZATION=f"Bearer {access}")
        me_resp = api_client.get("/api/v1/auth/me/")
        assert me_resp.status_code == 200
        assert me_resp.json()["data"]["email"] == receptionist_user.email

    def test_login_invalid_password_fails(self, api_client, receptionist_user):
        resp = api_client.post(
            "/api/v1/auth/login/",
            {"email": receptionist_user.email, "password": "WrongPassword!"},
            format="json",
        )
        assert resp.status_code in (400, 401)
