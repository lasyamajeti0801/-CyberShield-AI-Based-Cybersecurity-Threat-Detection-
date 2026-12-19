from rest_framework import serializers
from .models import SecurityRiskSnapshot, UserBehaviorRecord


class UserBehaviorRecordSerializer(serializers.ModelSerializer):
    class Meta:
        model = UserBehaviorRecord
        fields = "__all__"


class SecurityRiskSnapshotSerializer(serializers.ModelSerializer):
    class Meta:
        model = SecurityRiskSnapshot
        fields = "__all__"
