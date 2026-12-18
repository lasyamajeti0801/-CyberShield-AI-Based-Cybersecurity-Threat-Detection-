from django.urls import include, path
from rest_framework.routers import DefaultRouter
from .views import AnomalyComparisonView, AnomalyDetectView, AnomalyEventViewSet

router = DefaultRouter()
router.register(r"events", AnomalyEventViewSet, basename="anomaly-events")

urlpatterns = [
    path("detect/", AnomalyDetectView.as_view(), name="anomaly-detect"),
    path("history/", AnomalyComparisonView.as_view(), name="anomaly-history"),
    path("", include(router.urls)),
]
