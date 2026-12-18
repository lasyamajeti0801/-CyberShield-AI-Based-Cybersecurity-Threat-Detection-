from django.urls import include, path
from rest_framework.routers import DefaultRouter
from .views import (
    DashboardSummaryView,
    SecurityRiskScoreView,
    UBAAnalyzeView,
    UserBehaviorRecordViewSet,
)

router = DefaultRouter()
router.register(r"uba/events", UserBehaviorRecordViewSet, basename="uba-events")

urlpatterns = [
    path("dashboard/", DashboardSummaryView.as_view(), name="dashboard-summary"),
    path("uba/analyze/", UBAAnalyzeView.as_view(), name="uba-analyze"),
    path("risk-score/", SecurityRiskScoreView.as_view(), name="risk-score"),
    path("", include(router.urls)),
]
