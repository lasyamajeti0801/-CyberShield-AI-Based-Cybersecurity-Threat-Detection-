from rest_framework import status, viewsets
from rest_framework.decorators import action
from rest_framework.response import Response
from assets.models import Asset
from authentication.permissions import ReadOnlyOrAnalyst
from .models import Vulnerability
from .serializers import VulnerabilitySerializer


class VulnerabilityViewSet(viewsets.ModelViewSet):
    queryset = Vulnerability.objects.select_related("affected_asset").all()
    serializer_class = VulnerabilitySerializer
    permission_classes = [ReadOnlyOrAnalyst]
    filterset_fields = ["severity", "remediation_status", "category"]
    search_fields = ["cve_id", "title", "asset_name", "category"]
    ordering_fields = ["cvss_score", "discovered_at", "remediation_status"]

    @action(detail=False, methods=["post"])
    def import_report(self, request):
        """Import vulnerability assessment records in bulk."""
        items = request.data.get("vulnerabilities") or []
        if not isinstance(items, list) or not items:
            return Response(
                {"detail": "Provide a non-empty 'vulnerabilities' list."},
                status=status.HTTP_400_BAD_REQUEST,
            )
        created = []
        for item in items[:500]:
            asset_obj = None
            asset_name = item.get("asset_name", "")
            if asset_name:
                asset_obj = Asset.objects.filter(device_name=asset_name).first()
            v = Vulnerability.objects.create(
                cve_id=item.get("cve_id", "CVE-2026-0000"),
                title=item.get("title", "Imported Finding"),
                category=item.get("category", "CONFIGURATION"),
                cvss_score=float(item.get("cvss_score", 5.0)),
                affected_asset=asset_obj,
                asset_name=asset_name,
                description=item.get("description", ""),
                remediation_recommendation=item.get("remediation_recommendation", "Apply vendor security patch."),
            )
            created.append(v)
        return Response(
            {"imported": len(created), "results": VulnerabilitySerializer(created, many=True).data},
            status=status.HTTP_201_CREATED,
        )
