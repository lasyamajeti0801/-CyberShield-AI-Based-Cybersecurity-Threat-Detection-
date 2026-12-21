"""Tests for SecurityHeadersMiddleware."""
from django.http import HttpResponse
from django.test import RequestFactory
from cybershield.middleware import SecurityHeadersMiddleware


def test_security_headers_middleware_adds_headers_and_request_id():
    rf = RequestFactory()
    req = rf.get("/api/v1/health/")
    mw = SecurityHeadersMiddleware(lambda r: HttpResponse("ok"))
    resp = mw(req)
    assert resp["X-Content-Type-Options"] == "nosniff"
    assert resp["X-Frame-Options"] == "DENY"
    assert "X-Request-ID" in resp
    assert "Permissions-Policy" in resp
