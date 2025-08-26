import logging

from django.core.management.base import BaseCommand
from django.utils.text import slugify
from accesos.functions import get_mufasa_data
from accesos.models import Parametro, Student

logger = logging.getLogger(__name__)

class Command(BaseCommand):
    help = "Consulta los cursos inscritos de una persona en un periodo usando la API de MUFASA"

    def handle(self, *args, **options):
        periodo_actual = Parametro.objects.get(identificador="periodo_actual").valor
        cursos_dcc = [849290, 849294, 849274, 849278, 849282]

        endpoint = f"/cursos_inscritos?periodo={periodo_actual}"
        cursos = get_mufasa_data(endpoint)

        if not cursos:
            self.stdout.write(self.style.ERROR("No se encontraron cursos inscritos para esa persona y periodo."))
            return
        
        ruts_alumnos = set()

        for curso in cursos:
            id_curso = curso["id_curso"]
            if id_curso not in cursos_dcc:
                continue
            rut_alumno = curso["rut"]
            ruts_alumnos.add(rut_alumno)

        self.stdout.write(self.style.SUCCESS(f"Estudiantes inscritos en cursos DCC: {len(ruts_alumnos)}"))
        for rut in ruts_alumnos:
            personas = get_mufasa_data(f"/personas?rut[]={int(rut)}")
            persona = personas[0]
            nombre = f"{persona.get('nombre1', '')} {persona.get('nombre2', '')} {persona.get('apellido1', '')} {persona.get('apellido2', '')}".strip()
            email = persona.get("email", f"{persona['rut']}@sinemail.cl")
            rut_alumno = str(persona["rut"])
            split_rut = list(rut_alumno)
            split_rut.reverse()
            serie = [2,3,4,5,6,7]
            for i in range(len(split_rut)):
                split_rut[i] = int(split_rut[i]) * serie[i % len(serie)]
            total = sum(split_rut)
            dv = 11 - (total % 11) 
            rut_final = f"{rut_alumno}{dv if dv < 10 else 'K' if dv == 10 else 0}"

            estudiante, created = Student.objects.update_or_create(
                RUT=rut_final,
                defaults={
                    "name": nombre.title(),
                    "email": email.lower(),
                    "is_student": 1,
                    "is_local": False,
                    "is_regular": True,
                    "is_DCC": True,
                    "slug_name": slugify(nombre),
                },
            )

            if created:
                logger.info(f"✅ Estudiante creado: {estudiante.name} ({estudiante.RUT})")
            else:
                logger.info(f"🔁 Estudiante actualizado: {estudiante.name} ({estudiante.RUT})")
