from django.core.management.base import BaseCommand

from accesos.functions import get_mufasa_data


class Command(BaseCommand):
    help = "Consulta los cursos que pertenecen al departamento de computación en la API de MUFASA"

    def handle(self, *args, **options):
        periodo = "2025.1"
        cursos = get_mufasa_data(f"/cursos?periodo={periodo}")
        if not cursos:
            self.stdout.write(self.style.ERROR("No se pudo obtener la lista de cursos."))
            return

        self.stdout.write(self.style.SUCCESS(f"Cursos encontrados: {len(cursos)}"))
        id_institucion_DCC = "5"
        for curso in cursos:
            id_inst = curso["id_institucion"]
            if id_inst != id_institucion_DCC:
                continue
            id_curso = curso.get("id_curso", "Sin id")
            nombre = curso.get("nombre", "Sin nombre")
            codigo = curso.get("codigo", "Sin codigo")
            seccion = curso.get("seccion", "Sin seccion")
            self.stdout.write(f"- {id_curso}: {codigo} - {seccion}, {nombre}")
