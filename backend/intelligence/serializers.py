from rest_framework import serializers
from .models import ThreatIndicator


class ThreatIndicatorSerializer(serializers.ModelSerializer):
    class Meta:
        model = ThreatIndicator
        fields = "__all__"
