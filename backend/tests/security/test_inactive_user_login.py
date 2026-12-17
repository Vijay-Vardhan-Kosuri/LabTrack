"""Security test verifying inactive users cannot log in."""
import pytest


@pytest.mark.django_db
class TestInactiveUserSecurity:
    def test_deactivated_user_login_rejected(self, api_client, receptionist_user):
        receptionist_user.is_active = False
        receptionist_user.save(update_fields=["is_active"])
        resp = api_client.post(
            "/api/v1/auth/login/",
            {"email": receptionist_user.email, "password": "TestPassword@123!"},
            format="json",
        )
        assert resp.status_code == 401
