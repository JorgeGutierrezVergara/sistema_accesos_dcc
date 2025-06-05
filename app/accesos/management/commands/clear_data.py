from django.core.management.base import BaseCommand
from django.core.management import call_command
from accesos.models import TokenID, Person
import json

class Command(BaseCommand):
    help = "Carga los datos de _fixtures/accesos.json y _fixtures/cards.json en la base de datos"

    def handle(self, *args, **options):
        TokenID.objects.all().delete()
        Person.objects.all().delete()