"""
LabTrack Login Attempt Middleware
Tracks failed login attempts and enforces account lockout.
"""
import logging
from django.utils import timezone

logger = logging.getLogger("apps.accounts")


class LoginAttemptMiddleware:
    """
    Middleware to unlock accounts whose lockout period has expired.
    This is a lightweight passthrough; the actual lockout enforcement
    is in the LoginSerializer.
    """
    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        response = self.get_response(request)
        return response
