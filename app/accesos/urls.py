# accesos/urls.py
from django.urls import path

from .views import IndexView

app_name = "accesos"

urlpatterns = [
    path("", IndexView.as_view(), name="index"),
]