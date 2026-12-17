"""
LabTrack Core Utilities
Shared helper functions used across the application.
"""
import uuid
import hashlib
import hmac
import string
import random
from datetime import datetime
from django.conf import settings
from django.utils import timezone


def generate_unique_id(prefix: str, length: int = 8) -> str:
    """
    Generate a unique ID with a given prefix.
    Example: PAT-20241215-X7K9PQ2M
    """
    date_part = timezone.now().strftime("%Y%m%d")
    random_part = "".join(random.choices(string.ascii_uppercase + string.digits, k=length))
    return f"{prefix}-{date_part}-{random_part}"


def generate_patient_id() -> str:
    return generate_unique_id(settings.LABTRACK["PATIENT_ID_PREFIX"], 8)


def generate_order_id() -> str:
    return generate_unique_id(settings.LABTRACK["ORDER_ID_PREFIX"], 8)


def generate_sample_id() -> str:
    return generate_unique_id(settings.LABTRACK["SAMPLE_ID_PREFIX"], 10)


def generate_report_id() -> str:
    return generate_unique_id(settings.LABTRACK["REPORT_ID_PREFIX"], 8)


def generate_invoice_id() -> str:
    return generate_unique_id(settings.LABTRACK["INVOICE_ID_PREFIX"], 8)


def generate_verification_token(length: int = 64) -> str:
    """Generate a cryptographically secure token."""
    return uuid.uuid4().hex + uuid.uuid4().hex


def sign_data(data: str) -> str:
    """HMAC-SHA256 sign a string using the report signing key."""
    key = settings.LABTRACK["REPORT_SIGNING_KEY"].encode("utf-8")
    signature = hmac.new(key, data.encode("utf-8"), hashlib.sha256).hexdigest()
    return signature


def verify_signature(data: str, signature: str) -> bool:
    """Verify an HMAC-SHA256 signature."""
    expected = sign_data(data)
    return hmac.compare_digest(expected, signature)


def calculate_age(date_of_birth) -> int:
    """Calculate age in years from a date_of_birth."""
    today = timezone.now().date()
    if isinstance(date_of_birth, datetime):
        date_of_birth = date_of_birth.date()
    return (
        today.year
        - date_of_birth.year
        - ((today.month, today.day) < (date_of_birth.month, date_of_birth.day))
    )


def mask_phone_number(phone: str) -> str:
    """Mask a phone number for safe display: show last 4 digits only."""
    if not phone or len(phone) < 4:
        return "****"
    return "*" * (len(phone) - 4) + phone[-4:]


def mask_email(email: str) -> str:
    """Mask email address: show first character and domain."""
    if "@" not in email:
        return "****"
    local, domain = email.split("@", 1)
    masked_local = local[0] + "*" * (len(local) - 1) if len(local) > 1 else "*"
    return f"{masked_local}@{domain}"


def sanitize_filename(filename: str) -> str:
    """Remove unsafe characters from a filename."""
    safe = string.ascii_letters + string.digits + "._-"
    return "".join(c if c in safe else "_" for c in filename)


def format_currency(amount, currency: str = "INR") -> str:
    """Format a decimal amount as currency string."""
    return f"{currency} {amount:,.2f}"
