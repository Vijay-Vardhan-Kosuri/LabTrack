"""Security tests for account lockout after repeated failed logins."""
import pytest


@pytest.mark.django_db
class TestAccountLockoutSecurity:
    def test_account_locks_after_max_failed_attempts(self, api_client, receptionist_user, settings):
        settings.LOGIN_ATTEMPTS_LIMIT = 3
        settings.LOGIN_LOCKOUT_DURATION = 300
        for _ in range(3):
            api_client.post(
                "/api/v1/auth/login/",
                {"email": receptionist_user.email, "password": "WrongPassword!"},
                format="json",
            )
        # Even with correct password, locked account must be denied
        resp = api_client.post(
            "/api/v1/auth/login/",
            {"email": receptionist_user.email, "password": "TestPassword@123!"},
            format="json",
        )
        assert resp.status_code == 401
