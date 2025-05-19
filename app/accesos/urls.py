# accesos/urls.py
from django.urls import path

from .views import IndexView, ZoneCreateView

app_name = "accesos"

urlpatterns = [
    path("", IndexView.as_view(), name="index"),
    path("zone/create/", ZoneCreateView.as_view(), name="zone_create"),
]
