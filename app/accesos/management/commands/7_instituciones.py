from django.core.management.base import BaseCommand
from accesos.functions import get_mufasa_data

class Command(BaseCommand):
    help = "Consulta las instituciones existentes en la API de MUFASA"

    def handle(self, *args, **options):
        instituciones = get_mufasa_data("/instituciones")
        if not instituciones:
            self.stdout.write(self.style.ERROR("No se pudo obtener la lista de instituciones de MUFASA."))
            return

        self.stdout.write(self.style.SUCCESS(f"Instituciones encontradas: {len(instituciones)}"))
        for inst in instituciones:
            nombre = inst.get("nombre", "Sin nombre")
            id_inst = inst.get("id_institucion", "Sin id")
            sigla = inst.get("sigla", "Sin sigla")
            self.stdout.write(f"- {id_inst}: {nombre}, {sigla}")
            