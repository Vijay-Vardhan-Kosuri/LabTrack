"""
LabTrack Custom Exception Handling
"""

import logging

from django.core.exceptions import ValidationError as DjangoValidationError
from django.http import Http404

from rest_framework import status
from rest_framework.response import Response
from rest_framework.views import exception_handler

logger = logging.getLogger("apps.core")


def custom_exception_handler(exc, context):
    """
    Custom exception handler that provides consistent error response format.
    Format: { "error": "...", "detail": "...", "code": "..." }
    """
    # Let DRF handle standard API exceptions first
    response = exception_handler(exc, context)

    if response is not None:
        # Normalize error format
        error_data = {
            "success": False,
            "error": _get_error_code(response.status_code),
            "detail": response.data,
        }
        response.data = error_data
        return response

    # Handle Django validation errors
    if isinstance(exc, DjangoValidationError):
        return Response(
            {
                "success": False,
                "error": "validation_error",
                "detail": exc.message_dict if hasattr(exc, "message_dict") else {"non_field_errors": exc.messages},
            },
            status=status.HTTP_400_BAD_REQUEST,
        )

    # Handle Django 404
    if isinstance(exc, Http404):
        return Response(
            {"success": False, "error": "not_found", "detail": "The requested resource was not found."},
            status=status.HTTP_404_NOT_FOUND,
        )

    # Unhandled exceptions return None — DRF will handle as 500
    logger.exception("Unhandled exception in view: %s", context.get("view"))
    return None


def _get_error_code(status_code):
    codes = {
        400: "bad_request",
        401: "authentication_required",
        403: "permission_denied",
        404: "not_found",
        405: "method_not_allowed",
        409: "conflict",
        422: "unprocessable_entity",
        429: "rate_limit_exceeded",
        500: "server_error",
    }
    return codes.get(status_code, "error")


class LabTrackException(Exception):
    """Base exception for LabTrack business logic errors."""

    default_message = "An error occurred."
    default_code = "labtrack_error"
    status_code = status.HTTP_400_BAD_REQUEST

    def __init__(self, message=None, code=None):
        self.message = message or self.default_message
        self.code = code or self.default_code
        super().__init__(self.message)


class BusinessRuleViolation(LabTrackException):
    """Raised when a business rule is violated."""

    default_message = "This operation violates a business rule."
    default_code = "business_rule_violation"


class InvalidStatusTransition(LabTrackException):
    """Raised when an invalid state transition is attempted."""

    default_message = "This status transition is not allowed."
    default_code = "invalid_status_transition"


class PermissionDenied(LabTrackException):
    """Raised when a user lacks permission for an operation."""

    default_message = "You do not have permission to perform this action."
    default_code = "permission_denied"
    status_code = status.HTTP_403_FORBIDDEN


class DuplicateRecord(LabTrackException):
    """Raised when a duplicate record is detected."""

    default_message = "A record with these details already exists."
    default_code = "duplicate_record"
    status_code = status.HTTP_409_CONFLICT
