from django.urls import include, path
from rest_framework.routers import DefaultRouter
from .views import SecurityAlertViewSet

router = DefaultRouter()
router.register(r"", SecurityAlertViewSet, basename="security-alerts")

urlpatterns = [path("", include(router.urls))]
