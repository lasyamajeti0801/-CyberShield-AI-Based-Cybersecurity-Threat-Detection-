"""Root URL routing for CyberShield."""
from django.contrib import admin
from django.urls import include, path
from drf_spectacular.views import SpectacularAPIView, SpectacularSwaggerView
from .health import HealthCheckView, ReadinessCheckView

urlpatterns = [
    path("admin/", admin.site.urls),
    path("api/v1/health/", HealthCheckView.as_view(), name="health-check"),
    path("api/v1/health/ready/", ReadinessCheckView.as_view(), name="readiness-check"),
    path("api/v1/schema/", SpectacularAPIView.as_view(), name="api-schema"),
    path("api/v1/docs/", SpectacularSwaggerView.as_view(url_name="api-schema"), name="api-docs"),
    path("api/v1/auth/", include("authentication.urls")),
    path("api/v1/audit/", include("audit.urls")),
    path("api/v1/monitoring/", include("monitoring.urls")),
    path("api/v1/threats/", include("threats.urls")),
    path("api/v1/anomalies/", include("anomalies.urls")),
    path("api/v1/alerts/", include("alerts.urls")),
    path("api/v1/incidents/", include("incidents.urls")),
    path("api/v1/assets/", include("assets.urls")),
    path("api/v1/vulnerabilities/", include("vulnerabilities.urls")),
    path("api/v1/intelligence/", include("intelligence.urls")),
    path("api/v1/analytics/", include("analytics.urls")),
    path("api/v1/reports/", include("reports.urls")),
]
