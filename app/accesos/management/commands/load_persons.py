from django.core.management.base import BaseCommand
from django.core.management import call_command
from accesos.models import TokenID, Person
import json

class Command(BaseCommand):
    help = "Carga los datos de _fixtures/accesos.json y _fixtures/cards.json en la base de datos"

    def handle(self, *args, **options):
        TokenID.objects.all().delete()
        Person.objects.all().delete()

        self.stdout.write(self.style.NOTICE("Cargando datos de _fixtures/accesos.json..."))
        with open('_fixtures/accesos.json', 'r', encoding='utf-8') as file:
            persons = json.load(file)
            for raw_person in persons:
                if raw_person['model'] != 'accesos.person':
                    continue
                person = raw_person['fields']
                person_rut = person['RUT']
                split_rut = list(person_rut)
                split_rut.reverse()
                serie = [2,3,4,5,6,7]
                for i in range(len(split_rut)):
                    split_rut[i] = int(split_rut[i]) * serie[i % len(serie)]
                total = sum(split_rut)
                dv = 11 - (total % 11) 
                rut = f"{person_rut}-{dv if dv < 10 else 'K' if dv == 10 else 0}"
                
                Person.objects.create(
                    RUT=rut,
                    name=person['name'],
                    email=person['email'],
                    is_student=person['is_student'],
                    is_local=person['is_local'],
                    slug_name=person['slug_name']
                )
        
        self.stdout.write(self.style.SUCCESS("Datos de persons.json cargados correctamente."))
                
