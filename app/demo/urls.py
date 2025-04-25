from django.urls import path

from .views import FaqUpdateView, FaqView, IndexView, ParametroFormView

app_name = "demo"
urlpatterns = [
    path("", IndexView.as_view(), name="index"),
    path("faq", FaqView.as_view(), name="faq"),
    path("faq/update", FaqUpdateView.as_view(), name="faq_update"),
    path("configuracion", ParametroFormView.as_view(), name="configuracion"),
]
