from rest_framework import serializers

from .models import AccessLog


class AccessLogSerializer(serializers.ModelSerializer):
    # Format timestamp as [YYYY-MM-DD HH:MM:SS]
    timestamp = serializers.DateTimeField(format="[%Y-%m-%d %H:%M:%S]", read_only=True)
    class Meta:
        model = AccessLog
        fields = ["id", "card_id", "door_name", "access_granted", "timestamp"]
        read_only_fields = ["id", "timestamp"]
