from rest_framework import viewsets
from rest_framework.decorators import action
from rest_framework.response import Response
from authentication.permissions import ReadOnlyOrAnalyst
from .models import Asset
from .serializers import AssetSerializer
from .services import recalculate_asset_risk


class AssetViewSet(viewsets.ModelViewSet):
    queryset = Asset.objects.all()
    serializer_class = AssetSerializer
    permission_classes = [ReadOnlyOrAnalyst]
    filterset_fields = ["asset_type", "status", "security_risk_level", "criticality"]
    search_fields = ["device_name", "ip_address", "owner", "operating_system", "department"]
    ordering_fields = ["device_name", "risk_score", "created_at"]

    @action(detail=True, methods=["post"])
    def recalculate_risk(self, request, pk=None):
        asset = self.get_object()
        updated = recalculate_asset_risk(asset)
        return Response(AssetSerializer(updated).data)