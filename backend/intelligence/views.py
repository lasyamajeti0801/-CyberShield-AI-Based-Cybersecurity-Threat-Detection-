from rest_framework import status, viewsets
from rest_framework.decorators import action
from rest_framework.response import Response
from authentication.permissions import ReadOnlyOrAnalyst
from .models import ThreatIndicator
from .serializers import ThreatIndicatorSerializer
from .services import correlate_active_ip_indicators


class ThreatIndicatorViewSet(viewsets.ModelViewSet):
    queryset = ThreatIndicator.objects.all()
    serializer_class = ThreatIndicatorSerializer
    permission_classes = [ReadOnlyOrAnalyst]
    filterset_fields = ["indicator_type", "category", "severity", "is_active", "source_feed"]
    search_fields = ["value", "category", "source_feed", "description"]
    ordering_fields = ["last_seen", "confidence", "severity", "created_at"]

    @action(detail=False, methods=["get"])
    def correlate(self, request):
        matches = correlate_active_ip_indicators()
        return Response({"match_count": len(matches), "matches": matches})

    @action(detail=False, methods=["post"])
    def import_feed(self, request):
        """Import trusted threat intelligence feed entries."""
        items = request.data.get("indicators") or []
        if not isinstance(items, list) or not items:
            return Response(
                {"detail": "Provide a non-empty 'indicators' list."},
                status=status.HTTP_400_BAD_REQUEST,
            )
        created = []
        for item in items[:500]:
            ind = ThreatIndicator.objects.create(
                indicator_type=item.get("indicator_type", "IP"),
                value=item.get("value", ""),
                category=item.get("category", "C2_SERVER"),
                severity=item.get("severity", "HIGH"),
                confidence=float(item.get("confidence", 0.85)),
                source_feed=item.get("source_feed", "Trusted-Intel-Feed"),
                description=item.get("description", ""),
            )
            created.append(ind)
        return Response(
            {"imported": len(created), "results": ThreatIndicatorSerializer(created, many=True).data},
            status=status.HTTP_201_CREATED,
        )