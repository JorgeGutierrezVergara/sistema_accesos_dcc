from datetime import datetime

from django.core.management.base import BaseCommand


class Command(BaseCommand):
    help = "Imprime el año ingresado si está en el rango entre 2010 y el año actual"

    def add_arguments(self, parser):
        parser.add_argument("year", nargs="?", type=int, default=datetime.now().year)

    def handle(self, **options):
        year = options["year"]
        current_year = datetime.now().year

        if year < 2010 or year > current_year:
            self.stdout.write(self.style.ERROR("El año debe estar en el rango entre 2010 y el año actual."))
        else:
            self.stdout.write(self.style.SUCCESS(f"Año ingresado: {year}"))
