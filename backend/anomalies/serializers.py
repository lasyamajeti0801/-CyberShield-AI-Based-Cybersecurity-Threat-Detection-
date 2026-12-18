from rest_framework import serializers
from .models import AnomalyEvent


class AnomalyEventSerializer(serializers.ModelSerializer):
    class Meta:
        model = AnomalyEvent
        fields = "__all__"
