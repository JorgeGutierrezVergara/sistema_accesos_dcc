import json

from django.core.management import call_command
from django.core.management.base import BaseCommand

from accesos.models import Person, TokenID


class Command(BaseCommand):
    help = "Carga los datos de _fixtures/accesos.json y _fixtures/cards.json en la base de datos"

    def handle(self, *args, **options):
        TokenID.objects.all().delete()
        Person.objects.all().delete()
