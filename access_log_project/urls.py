from django.urls import include, path
from django.views.generic import RedirectView

urlpatterns = [
    path("", RedirectView.as_view(url="api/logs/", permanent=False)),
    path("api/", include("access_control.urls")),
]
