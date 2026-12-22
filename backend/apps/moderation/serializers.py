from rest_framework import serializers

from apps.moderation.models import ContentReport


class ContentReportSerializer(serializers.ModelSerializer):
    class Meta:
        model = ContentReport
        fields = [
            "id",
            "session",
            "template",
            "reason",
            "details",
            "status",
            "created_at",
        ]
        read_only_fields = ["id", "status", "created_at"]
