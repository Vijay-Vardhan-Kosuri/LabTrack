"""Security tests for JWT token refresh and logout blacklisting."""
import pytest


@pytest.mark.django_db
class TestJWTSecurity:
    def test_refresh_token_rotation_and_logout_blacklist(self, api_client, receptionist_user):
        login_resp = api_client.post(
            "/api/v1/auth/login/",
            {"email": receptionist_user.email, "password": "TestPassword@123!"},
            format="json",
        )
        assert login_resp.status_code == 200
        refresh = login_resp.json()["data"]["refresh"]
        access = login_resp.json()["data"]["access"]

        api_client.credentials(HTTP_AUTHORIZATION=f"Bearer {access}")
        logout_resp = api_client.post("/api/v1/auth/logout/", {"refresh": refresh}, format="json")
        assert logout_resp.status_code == 200

        # Refreshing with blacklisted token must fail
        refresh_resp = api_client.post("/api/v1/auth/token/refresh/", {"refresh": refresh}, format="json")
        assert refresh_resp.status_code == 401
