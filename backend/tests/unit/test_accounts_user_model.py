"""Unit tests for custom User model and authentication helpers."""
import pytest
from django.utils import timezone
from apps.accounts.constants import Role, Permission
from apps.accounts.models import User


@pytest.mark.django_db
class TestUserModel:
    def test_create_user_normalizes_email(self):
        user = User.objects.create_user(
            email="TestUser@EXAMPLE.COM",
            password="SecurePassword@123",
            first_name="Test",
            last_name="User",
        )
        assert user.email == "TestUser@example.com"
        assert user.check_password("SecurePassword@123")
        assert user.full_name == "Test User"

    def test_create_user_requires_email(self):
        with pytest.raises(ValueError, match="Email is required"):
            User.objects.create_user(email="", password="SecurePassword@123")

    def test_failed_login_lockout_policy(self, settings):
        settings.LOGIN_ATTEMPTS_LIMIT = 3
        settings.LOGIN_LOCKOUT_DURATION = 300
        user = User.objects.create_user(
            email="lockout@labtrack.test",
            password="SecurePassword@123",
            first_name="Lock",
            last_name="Out",
        )
        assert not user.is_locked
        user.increment_failed_login()
        user.increment_failed_login()
        assert not user.is_locked
        user.increment_failed_login()
        assert user.is_locked
        assert user.locked_until > timezone.now()

        user.reset_failed_login()
        assert not user.is_locked
        assert user.failed_login_attempts == 0

    def test_role_and_permission_checks(self, super_admin_user, receptionist_user, patient_user):
        assert super_admin_user.has_role(Role.SUPER_ADMIN)
        assert super_admin_user.has_permission(Permission.ROLE_MANAGE)
        assert receptionist_user.has_role(Role.RECEPTIONIST)
        assert receptionist_user.has_permission(Permission.PATIENT_CREATE)
        assert not receptionist_user.has_permission(Permission.ROLE_MANAGE)
        assert not patient_user.has_permission(Permission.PATIENT_CREATE)
