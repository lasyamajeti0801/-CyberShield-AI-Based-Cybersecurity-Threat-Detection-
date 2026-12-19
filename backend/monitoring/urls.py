"""URL routes for network traffic monitoring and datasets."""
from django.urls import include, path
from rest_framework.routers import DefaultRouter
from .views import (
    DatasetRecordViewSet,
    DatasetUploadView,
    NetworkTrafficLogViewSet,
    TrafficAnalyticsView,
    TrafficIngestView,
)

router = DefaultRouter()
router.register(r"logs", NetworkTrafficLogViewSet, basename="traffic-logs")
router.register(r"datasets/records", DatasetRecordViewSet, basename="dataset-records")

urlpatterns = [
    path("ingest/", TrafficIngestView.as_view(), name="traffic-ingest"),
    path("analytics/", TrafficAnalyticsView.as_view(), name="traffic-analytics"),
    path("datasets/", DatasetUploadView.as_view(), name="dataset-upload"),
    path("", include(router.urls)),
]
