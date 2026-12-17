"""Unit tests for PasswordResetToken and EmailVerificationToken."""
from datetime import timedelta
import pytest
from django.utils import timezone
from apps.accounts.models import EmailVerificationToken, PasswordResetToken


@pytest.mark.django_db
class TestAccountTokens:
    def test_password_reset_token_expiry(self, receptionist_user):
        valid_tok = PasswordResetToken.objects.create(
            user=receptionist_user,
            token="valid-token-123",
            expires_at=timezone.now() + timedelta(hours=1),
        )
        expired_tok = PasswordResetToken.objects.create(
            user=receptionist_user,
            token="expired-token-123",
            expires_at=timezone.now() - timedelta(hours=1),
        )
        assert valid_tok.is_valid
        assert not expired_tok.is_valid

    def test_email_verification_token_expiry(self, receptionist_user):
        tok = EmailVerificationToken.objects.create(
            user=receptionist_user,
            token="email-tok-123",
            expires_at=timezone.now() + timedelta(hours=24),
        )
        assert not tok.is_expired
