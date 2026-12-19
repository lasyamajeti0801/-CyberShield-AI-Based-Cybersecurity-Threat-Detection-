from django.urls import include, path
from rest_framework.routers import DefaultRouter
from .views import ThreatIndicatorViewSet

router = DefaultRouter()
router.register(r"", ThreatIndicatorViewSet, basename="threat-indicators")

urlpatterns = [path("", include(router.urls))]
