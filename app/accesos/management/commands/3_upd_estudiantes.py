import pandas as pd
from django.contrib.auth.models import Group, User
from django.core.management.base import BaseCommand
from util.models import Parametro

from accesos.functions import get_mufasa_data
from accesos.groups import ESTUDIANTES_DOCTORADO, ESTUDIANTES_EC, ESTUDIANTES_INGENIERIA, ESTUDIANTES_MAGISTER, ESTUDIANTES_MTI


class Command(BaseCommand):
    help = "Actualiza los grupos automáticos de Estudiantes si están activos en sus carreras"

    def handle(self, *args, **options):
        carreras = pd.DataFrame(get_mufasa_data("/carreras"))
        # relaciono grupos con codigos de carrera desde los Parámetros
        GRUPO_CODIGOS = {
            ESTUDIANTES_INGENIERIA: Parametro.objects.filter(identificador="codigos_ingenieria_csv").first().valor,
            ESTUDIANTES_DOCTORADO: Parametro.objects.filter(identificador="codigos_doctorado_csv").first().valor,
            ESTUDIANTES_EC: Parametro.objects.filter(identificador="codigos_ec_csv").first().valor,
            ESTUDIANTES_MAGISTER: Parametro.objects.filter(identificador="codigos_magister_csv").first().valor,
            ESTUDIANTES_MTI: Parametro.objects.filter(identificador="codigos_mti_csv").first().valor,
        }
        carreras = carreras[carreras["id_carrera"].isin([codigo for _, codigos in GRUPO_CODIGOS.items() for codigo in codigos.split(",")])]
        # cambio codigos de carrera por ids de carrera de la API
        for grupo, codigos in GRUPO_CODIGOS.items():
            GRUPO_CODIGOS[grupo] = ",".join(
                [str(carreras[carreras["id_carrera"] == codigo]["id"].values[0]) for codigo in codigos.split(",")]
            )

        for grupo, ids in GRUPO_CODIGOS.items():
            self.stdout.write(self.style.SUCCESS(f"Actualizando grupo {grupo} con códigos: {codigos}"))
            grupo = Group.objects.get(name=grupo)
            grupo.user_set.clear()

            ruts = pd.DataFrame()
            for ids in codigos.split(","):
                estudiantes = pd.DataFrame(get_mufasa_data(f"/carreras-alumno?carrera={id}"))
                # TODO definir que es "activo" y filtrar por activo
                ruts = ruts.append(estudiantes["rut"].unique())
            ruts = ruts.drop_duplicates()
            self.stdout.write(self.style.SUCCESS(f"Se encontraron {len(ruts)} estudiantes para el grupo"))

        creados = 0
        for rut in ruts:
            user, created = User.objects.get_or_create(username=rut, defaults={"password": ""})
            if created:
                creados += 1
            grupo.user_set.add(user)
        self.stdout.write(self.style.SUCCESS(f"Se crearon {creados} usuarios nuevos"))
        self.stdout.write(self.style.SUCCESS("Proceso terminado"))
