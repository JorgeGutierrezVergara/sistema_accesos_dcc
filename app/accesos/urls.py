# accesos/urls.py
from django.urls import path

from .views import IndexView, ZoneCreateView

from . import views

app_name = "accesos"

urlpatterns = [
    path("", IndexView.as_view(), name="index"),
    path("zone/create/", ZoneCreateView.as_view(), name="zone_create"),
    path("home", views.index, name="home"),
    path("persons", views.admin_person, name="admin_person"),
    path("groups", views.admin_group, name="admin_group"),
    path("zones", views.admin_zone, name="admin_zone"),
    path("access", views.admin_access, name="admin_access"),
]
