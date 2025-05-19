# accesos/urls.py
from django.urls import path

from .views import (
    AdminAccessView,
    AdminGroupView,
    AdminPersonView,
    AdminZoneView,
    CreateAccessView,
    EditAccessView,
    EditGroupView,
    EditPersonView,
    HomeView,
)

app_name = "accesos"

urlpatterns = [
    path("", HomeView.as_view(), name="home"),
    # Accesos
    path("admin/", AdminAccessView.as_view(), name="admin_access"),
    path("create/", CreateAccessView.as_view(), name="create_access"),
    path("edit/<int:id>/", EditAccessView.as_view(), name="edit_access"),
    # Grupos
    path("admin-groups/", AdminGroupView.as_view(), name="admin_group"),
    path("create-group/", AdminGroupView.as_view(), name="create_group"),
    path("edit-group/<int:id>/", EditGroupView.as_view(), name="edit_group"),
    # Personas
    path("admin-persons/", AdminPersonView.as_view(), name="admin_person"),
    path("create-person/", AdminPersonView.as_view(), name="create_person"),
    path("edit-person/<int:id>/", EditPersonView.as_view(), name="edit_person"),
    # Zonas
    path("admin-zones/", AdminZoneView.as_view(), name="admin_zone"),
    path("create-zone/", AdminZoneView.as_view(), name="create_zone"),
    path("edit-zone/<int:id>/", AdminZoneView.as_view(), name="edit_zone"),
]
