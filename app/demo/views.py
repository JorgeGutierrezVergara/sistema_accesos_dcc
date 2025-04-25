from datetime import datetime

from django.contrib.auth.mixins import AccessMixin
from django.urls import reverse_lazy
from django.views.generic import TemplateView, UpdateView

from .config import ModuleConfigMixin
from .forms import ParametroFormSet
from .models import Parametro, Texto


class IndexView(ModuleConfigMixin, TemplateView):
    template_name = "demo/index.html"

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["fecha_limite_entrega"], _ = Parametro.objects.get_or_create(
            identificador="fecha_limite_entrega",
            defaults={"nombre": "Fecha Límite", "valor": datetime.now().strftime("%Y-%m-%d %H:%M:%S"), "tipo": Parametro.Tipo.FECHA_HORA},
        )
        context["fecha_limite_revision"], _ = Parametro.objects.get_or_create(
            identificador="fecha_limite_revision",
            defaults={"nombre": "Fecha Límite", "valor": datetime.now().strftime("%Y-%m-%d %H:%M:%S"), "tipo": Parametro.Tipo.FECHA_HORA},
        )
        context["active"] = "Demo"
        return context


class FaqView(ModuleConfigMixin, TemplateView):
    template_name = "demo/faq.html"

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["faq"], _ = Texto.objects.get_or_create(identificador="faq", defaults={})
        context["active"] = "Preguntas Frecuentes"
        return context


class FaqUpdateView(ModuleConfigMixin, UpdateView):
    model = Texto
    template_name = "demo/faq_update.html"
    fields = ["texto"]

    def get_object(self, queryset=None):
        return Texto.objects.filter(identificador="faq").first()

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["active"] = "Preguntas Frecuentes"
        return context

    def get_success_url(self):
        self.msg_success("Contenido actualizado")
        return reverse_lazy("demo:faq")


class ParametroFormView(ModuleConfigMixin, AccessMixin, TemplateView):
    template_name = "demo/parametro_update.html"
    parametros = ["fecha_limite_entrega", "fecha_limite_revision"]

    def dispatch(self, request, *args, **kwargs):
        if request.user.is_superuser:
            return super().dispatch(request, *args, **kwargs)
        return self.handle_no_permission()

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["active"] = "Demo"
        context["formset"] = ParametroFormSet.create(identificadores=self.parametros)
        return context

    def post(self, request, *args, **kwargs):
        formset = ParametroFormSet.create(identificadores=self.parametros, data=request.POST)
        if not formset.is_valid():
            self.msg_error("Error")
            return self.get(request, formset=formset, *args, **kwargs)
        for i in range(len(formset)):
            formset[i].post_valor()
        formset.save()
        self.msg_guardado()
        return self.get(request, *args, **kwargs)
