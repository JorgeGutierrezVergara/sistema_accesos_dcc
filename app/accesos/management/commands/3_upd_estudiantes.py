import logging

from django.core.management.base import BaseCommand
from django.utils.text import slugify

from accesos.functions import get_mufasa_data, grouper
from accesos.models import Parametro, Programa, Student

logger = logging.getLogger(__name__)


class Command(BaseCommand):
    help = "Actualiza los grupos automáticos de Estudiantes si están activos en sus carreras"

    def handle(self, *args, **options):
        periodo_actual = Parametro.objects.get(identificador="periodo_actual").valor
        print(f"Actualizando estudiantes para el periodo {periodo_actual}")

        # Obtener programas válidos
        programas = Programa.objects.all()
        id_programas = list(map(int, programas.values_list("mufasa_id", flat=True)))

        # Obtener alumnos del periodo actual
        carreras_alumnos = get_mufasa_data("/carreras_alumnos")

        ruts_alumnos = set()

        for ca_alu in carreras_alumnos:
            carrera_id = ca_alu["id_carrera"]
            if carrera_id not in id_programas:
                continue
            rut_alumno = ca_alu["rut"]
            ruts_alumnos.add(rut_alumno)

        for rut in ruts_alumnos:
            print(f"Actualizando estudiante: {rut}")
            persona = get_mufasa_data(f"/personas?rut={int(rut)}")

            print(persona)

            # nombre = f"{persona.get('nombre1', '')} {persona.get('nombre2', '')} {persona.get('apellido1', '')} {persona.get('apellido2', '')}".strip()
            # email = persona.get("email", f"{persona['rut']}@sinemail.cl")
            # print(f"Actualizando estudiante: {nombre} ({persona['rut']})")
            # rut_alumno = persona["rut"]
            # estudiante, created = Student.objects.update_or_create(
            #     RUT=str(rut_alumno),
            #     defaults={
            #         "name": nombre.title(),
            #         "email": email.lower(),
            #         "is_student": 1,
            #         "is_local": True,
            #         "is_regular": True,
            #         "is_DCC": True,
            #         "slug_name": slugify(nombre),
            #     },
            # )

            # if created:
            #     logger.info(f"✅ Estudiante creado: {estudiante.name} ({estudiante.RUT})")
            # else:
            #     logger.info(f"🔁 Estudiante actualizado: {estudiante.name} ({estudiante.RUT})")
