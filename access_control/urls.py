from django.urls import include, path
from rest_framework.routers import DefaultRouter

from .views import AccessLogViewSet

router = DefaultRouter()
router.register(r"logs", AccessLogViewSet, basename="logs")

urlpatterns = [
    path("", include(router.urls)),
]
