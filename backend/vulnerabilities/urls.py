from django.urls import include, path
from rest_framework.routers import DefaultRouter
from .views import VulnerabilityViewSet

router = DefaultRouter()
router.register(r"", VulnerabilityViewSet, basename="vulnerabilities")

urlpatterns = [path("", include(router.urls))]
