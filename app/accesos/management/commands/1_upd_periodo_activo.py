from django.core.management.base import BaseCommand

from accesos.functions import get_mufasa_data
from accesos.models import Parametro


class Command(BaseCommand):
    help = "Actualiza el Periodo Activo desde MUFASA."

    def handle(self, *args, **options):
        api_response = get_mufasa_data("/periodos?activo=1")
        if not api_response:
            self.stdout.write(self.style.ERROR("No se pudo obtener el periodo activo de MUFASA."))
            return

        periodo_activo = api_response[0].get("id")  # '2025.1' como texto

        Parametro.objects.update_or_create(
            nombre="Periodo Activo",
            identificador="periodo_actual",
            defaults={"valor": periodo_activo, "tipo": Parametro.Tipo.TEXTO},
        )

        self.stdout.write(self.style.SUCCESS(f"Periodo Activo actualizado correctamente: {periodo_activo}"))
