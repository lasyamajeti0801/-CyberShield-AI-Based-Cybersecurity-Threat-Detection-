"""Health check endpoint for CyberShield API."""
from django.db import connection
from django.utils import timezone
from rest_framework import permissions, status
from rest_framework.response import Response
from rest_framework.views import APIView


class HealthCheckView(APIView):
    """Return service and database connectivity status."""

    permission_classes = [permissions.AllowAny]
    throttle_classes = []

    def get(self, request):
        db_ok = True
        try:
            with connection.cursor() as cursor:
                cursor.execute("SELECT 1")
                cursor.fetchone()
        except Exception:
            db_ok = False

        http_status = status.HTTP_200_OK if db_ok else status.HTTP_503_SERVICE_UNAVAILABLE
        return Response(
            {
                "status": "healthy" if db_ok else "degraded",
                "service": "CyberShield API",
                "database": "connected" if db_ok else "error",
                "timestamp": timezone.now().isoformat(),
            },
            status=http_status,
        )
