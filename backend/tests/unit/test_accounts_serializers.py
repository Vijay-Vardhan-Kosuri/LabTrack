"""Unit tests for Accounts serializers."""
import pytest
from apps.accounts.serializers import UserProfileSerializer, UserRegistrationSerializer


@pytest.mark.django_db
class TestAccountsSerializers:
    def test_registration_serializer_rejects_mismatched_passwords(self):
        s = UserRegistrationSerializer(
            data={
                "email": "mismatch@labtrack.test",
                "first_name": "Mis",
                "last_name": "Match",
                "password": "Password@1234",
                "confirm_password": "Different@1234",
            }
        )
        assert not s.is_valid()
        assert "confirm_password" in s.errors

    def test_user_profile_serializer_outputs_roles(self, receptionist_user):
        data = UserProfileSerializer(receptionist_user).data
        assert data["email"] == receptionist_user.email
        assert "receptionist" in data["roles"]
        assert isinstance(data["permissions"], list)
