from rest_framework import viewsets
from authentication.permissions import ReadOnlyOrAnalyst
from .models import Asset
from .serializers import AssetSerializer


class AssetViewSet(viewsets.ModelViewSet):
    queryset = Asset.objects.all()
    serializer_class = AssetSerializer
    permission_classes = [ReadOnlyOrAnalyst]
    filterset_fields = ["asset_type", "status", "security_risk_level", "criticality"]
    search_fields = ["device_name", "ip_address", "owner", "operating_system", "department"]
    ordering_fields = ["device_name", "risk_score", "created_at"]
