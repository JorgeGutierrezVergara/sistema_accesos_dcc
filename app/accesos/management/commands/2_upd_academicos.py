# from django.contrib.auth.models import Group, User
from django.core.management.base import BaseCommand

# from accesos.functions import get_mufasa_data, get_personas_data
# from accesos.groups import ACADEMICOS
# from util.models import Parametro


class Command(BaseCommand):
    help = "Actualiza el grupo automático de Académicos con personas que dictan cursos con código CC"

    def handle(self, *args, **options):
        pass
