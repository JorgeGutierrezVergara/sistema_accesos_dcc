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
    path("persons/<int:id>", views.edit_person, name="edit_person"),
    path("persons/add", views.create_person, name="create_person"),
    path("groups", views.admin_group, name="admin_group"),
    path("groups/<int:id>", views.edit_group, name="edit_group"),
    path("groups/add", views.create_group, name="create_group"),
    path("zones", views.admin_zone, name="admin_zone"),
    path("zones/<int:id>", views.edit_zone, name="edit_zone"),
    path("zones/add", views.create_zone, name="create_zone"),
    path("access", views.admin_access, name="admin_access"),
    path("access/<int:id>", views.edit_access, name="edit_access"),
    path("access/add", views.create_access, name="create_access"),
]
