from django.core.management.base import BaseCommand
from accesos.functions import get_mufasa_data
from accesos.models import Parametro, Programa, Student

# from accesos.models import Programa  # Descomenta si quieres guardar los programas

class Command(BaseCommand):
    help = "Consulta los programas existentes en la API de MUFASA"

    def handle(self, *args, **options):
        programas = get_mufasa_data("/carreras")
        if not programas:
            self.stdout.write(self.style.ERROR("No se pudo obtener la lista de programas de MUFASA."))
            return

        self.stdout.write(self.style.SUCCESS(f"Programas encontrados: {len(programas)}"))

        # Si quieres guardar en la base de datos, descomenta y ajusta:
        for prog in programas:
            if prog["id_carrera"] in [41, 44]:
                Programa.objects.update_or_create(
                    mufasa_id=prog["id_carrera"],
                    defaults={"nombre": prog["nombre"]}
                )
        self.stdout.write(self.style.SUCCESS("Programas actualizados en la base de datos."))
