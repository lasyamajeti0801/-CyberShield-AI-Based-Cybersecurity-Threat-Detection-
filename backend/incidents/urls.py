from django.urls import include, path
from rest_framework.routers import DefaultRouter
from .views import SecurityIncidentViewSet

router = DefaultRouter()
router.register(r"", SecurityIncidentViewSet, basename="security-incidents")

urlpatterns = [path("", include(router.urls))]
