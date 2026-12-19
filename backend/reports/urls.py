from django.urls import include, path
from rest_framework.routers import DefaultRouter
from .views import SecurityReportViewSet

router = DefaultRouter()
router.register(r"", SecurityReportViewSet, basename="security-reports")

urlpatterns = [path("", include(router.urls))]
