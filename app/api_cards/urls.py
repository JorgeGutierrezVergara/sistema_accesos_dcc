from django.urls import path

from .views import CardListCreateView

urlpatterns = [
    path("cards/", CardListCreateView.as_view(), name="card-list-create"),
]
