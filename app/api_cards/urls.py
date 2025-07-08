from django.urls import path

from .views import CardListCreateView
from django.shortcuts import redirect

urlpatterns = [
    path("cards/", CardListCreateView.as_view(), name="card-list-create"),
    path("", lambda request: redirect("/accesos/")),
]
