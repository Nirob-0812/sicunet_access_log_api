from rest_framework import viewsets
from django_filters.rest_framework import DjangoFilterBackend

from .models import AccessLog
from .serializers import AccessLogSerializer


class AccessLogViewSet(viewsets.ModelViewSet):
    """CRUD API for door access logs."""

    queryset = AccessLog.objects.all().order_by("-timestamp")
    serializer_class = AccessLogSerializer

    filter_backends = [DjangoFilterBackend]
    # Include the model primary key so the DRF browsable API "Filters" dialog
    # can filter by record ID (common expectation when users type e.g. "9").
    filterset_fields = ["id", "card_id", "door_name", "access_granted"]
