"""Unit tests for Core utility functions."""
from apps.core.utils import generate_unique_id, generate_verification_token, sign_data, verify_signature


class TestCoreUtils:
    def test_generate_unique_id_prefix(self):
        code1 = generate_unique_id("PAT")
        code2 = generate_unique_id("PAT")
        assert code1.startswith("PAT-")
        assert code1 != code2

    def test_generate_verification_token(self):
        t1 = generate_verification_token()
        t2 = generate_verification_token()
        assert len(t1) == 64
        assert t1 != t2

    def test_hmac_sign_and_verify(self):
        payload = "RPT-2026-001:VER123"
        sig = sign_data(payload)
        assert verify_signature(payload, sig)
        assert not verify_signature(payload + "x", sig)
