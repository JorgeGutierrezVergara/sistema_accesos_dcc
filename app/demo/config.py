import operator

from django.urls import reverse_lazy

from core.mixins import CoreModuleViewMixin


class ModuleConfigMixin(CoreModuleViewMixin):
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)

        # UI
        context["modulo"] = {"nombre": "Introducción al Trabajo de Título", "icono": "bi bi-award"}
        # ya hay algunos íconos en iconos
        context["iconos"] = {
            # navbar
            "home": "bi bi-journal-bookmark-fill",
            "faq": "bi bi-question-octagon-fill",
        }

        # público
        context["navbar"] = [
            {
                "texto": "Demo",
                "icono": context["iconos"]["home"],
                "url": reverse_lazy("demo:index"),
                "orden": 1,
            },
            {
                "texto": "Preguntas Frecuentes",
                "icono": context["iconos"]["faq"],
                "url": reverse_lazy("demo:faq"),
                "orden": 10,
            },
        ]

        context["navbar"] = sorted(context["navbar"], key=operator.itemgetter("orden"))

        return context
