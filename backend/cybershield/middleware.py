"""Security response headers and request-correlation ID middleware."""
import uuid


class SecurityHeadersMiddleware:
    """Attach defensive security headers and X-Request-ID correlation header."""

    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        request_id = request.META.get("HTTP_X_REQUEST_ID") or str(uuid.uuid4())
        request.cybershield_request_id = request_id
        response = self.get_response(request)
        response["X-Request-ID"] = request_id
        response.setdefault("X-Content-Type-Options", "nosniff")
        response.setdefault("X-Frame-Options", "DENY")
        response.setdefault("Permissions-Policy", "geolocation=(), microphone=(), camera=()")
        return response
