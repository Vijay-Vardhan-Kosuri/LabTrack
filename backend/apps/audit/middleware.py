"""
LabTrack Audit Middleware
Attaches client IP detection to the request object for downstream audit logging.
"""


def get_client_ip(request):
    """Extract the real client IP address from the request headers."""
    x_forwarded_for = request.META.get("HTTP_X_FORWARDED_FOR")
    if x_forwarded_for:
        return x_forwarded_for.split(",")[0].strip()
    return request.META.get("REMOTE_ADDR")


class AuditMiddleware:
    """
    Lightweight middleware that attaches `get_client_ip` and basic
    request metadata to the request object so views can include them
    in AuditLog entries without repeating the logic everywhere.
    """

    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        # Attach helpers before the view runs
        request.client_ip = get_client_ip(request)
        request.user_agent = request.META.get("HTTP_USER_AGENT", "")

        response = self.get_response(request)
        return response
