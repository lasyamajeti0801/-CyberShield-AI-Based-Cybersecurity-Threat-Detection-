from rest_framework import serializers
from .models import IncidentNote, IncidentTimelineEvent, SecurityIncident


class IncidentNoteSerializer(serializers.ModelSerializer):
    author_username = serializers.CharField(source="author.username", read_only=True, default="system")

    class Meta:
        model = IncidentNote
        fields = ["id", "incident", "author", "author_username", "content", "created_at"]
        read_only_fields = ["id", "incident", "author", "created_at"]


class IncidentTimelineSerializer(serializers.ModelSerializer):
    actor_username = serializers.CharField(source="actor.username", read_only=True, default="system")

    class Meta:
        model = IncidentTimelineEvent
        fields = ["id", "event_type", "description", "actor_username", "created_at"]


class SecurityIncidentSerializer(serializers.ModelSerializer):
    assigned_to_username = serializers.CharField(
        source="assigned_to.username", read_only=True, default=""
    )
    created_by_username = serializers.CharField(
        source="created_by.username", read_only=True, default=""
    )
    notes = IncidentNoteSerializer(many=True, read_only=True)
    timeline = IncidentTimelineSerializer(many=True, read_only=True)

    class Meta:
        model = SecurityIncident
        fields = [
            "id",
            "title",
            "description",
            "priority",
            "status",
            "category",
            "affected_asset",
            "assigned_to",
            "assigned_to_username",
            "created_by",
            "created_by_username",
            "resolution_report",
            "resolved_at",
            "created_at",
            "updated_at",
            "notes",
            "timeline",
        ]
        read_only_fields = ["id", "created_by", "resolved_at", "created_at", "updated_at"]
