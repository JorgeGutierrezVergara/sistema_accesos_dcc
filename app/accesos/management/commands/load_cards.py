from django.core.management.base import BaseCommand
from django.core.management import call_command
from accesos.models import TokenID, Person
import json

class Command(BaseCommand):
    help = "Carga los datos de _fixtures/accesos.json y _fixtures/cards.json en la base de datos"

    def handle(self, *args, **options):
        TokenID.objects.all().delete()

        self.stdout.write(self.style.NOTICE("Cargando datos de _fixtures/cards.json..."))
        with open('_fixtures/cards.json', 'r', encoding='utf-8') as file:
            cards = json.load(file)
            for raw_card in cards:
                card = raw_card['fields']
                card_rut = card['rut']
                #print(card_rut[:-2])
                person = Person.objects.all().filter(RUT=card_rut).first()
                if not person:
                    self.stdout.write(self.style.WARNING(f"Persona con RUT {card['rut']} no encontrada. Saltando..."))
                    continue
                self.stdout.write(self.style.SUCCESS(f"Procesando tarjeta para {person.name} ({card['rut']})"))
                TokenID.objects.create(
                    RUT=person,
                    RFIDCode=card['card_id'],
                    is_token_enabled=True
                )
        self.stdout.write(self.style.SUCCESS("Datos de cards.json cargados correctamente."))
