"""URL routes for audit logs and system settings."""
from django.urls import include, path
from rest_framework.routers import DefaultRouter
from .views import AuditLogViewSet, SystemConfigurationView

router = DefaultRouter()
router.register(r"logs", AuditLogViewSet, basename="audit-logs")

urlpatterns = [
    path("settings/", SystemConfigurationView.as_view(), name="system-settings"),
    path("", include(router.urls)),
]
