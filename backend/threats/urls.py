"""URL routes for threats, ML models, XAI, phishing, and malware metadata."""
from django.urls import include, path
from rest_framework.routers import DefaultRouter
from .views import (
    ExplainPredictionView,
    IntrusionDetectView,
    MalwareClassifyView,
    MalwareHistoryViewSet,
    MLModelVersionViewSet,
    PhishingAnalyzeView,
    PhishingHistoryViewSet,
    ThreatDetectionEventViewSet,
    TrainModelsView,
)

router = DefaultRouter()
router.register(r"models", MLModelVersionViewSet, basename="ml-models")
router.register(r"events", ThreatDetectionEventViewSet, basename="threat-events")
router.register(r"phishing/history", PhishingHistoryViewSet, basename="phishing-history")
router.register(r"malware/history", MalwareHistoryViewSet, basename="malware-history")

urlpatterns = [
    path("models/train/", TrainModelsView.as_view(), name="train-models"),
    path("detect/", IntrusionDetectView.as_view(), name="intrusion-detect"),
    path("explain/", ExplainPredictionView.as_view(), name="explain-prediction"),
    path("phishing/analyze/", PhishingAnalyzeView.as_view(), name="phishing-analyze"),
    path("malware/classify/", MalwareClassifyView.as_view(), name="malware-classify"),
    path("", include(router.urls)),
]
