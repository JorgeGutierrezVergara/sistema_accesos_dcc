from django.urls import reverse_lazy
from django.views.generic import CreateView, TemplateView

from .forms import ZoneForm
from .models import Zone


class IndexView(TemplateView):
    template_name = "accesos/index.html"


class ZoneCreateView(CreateView):
    model = Zone
    form_class = ZoneForm
    # template_name = "accesos/zone_form.html"
    success_url = reverse_lazy("accesos:index")
