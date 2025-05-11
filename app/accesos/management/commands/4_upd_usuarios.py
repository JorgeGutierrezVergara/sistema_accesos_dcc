from django.core.management.base import BaseCommand


class Command(BaseCommand):
    help = "Actualiza la información de Users que pertenecen a algún Group"

    def handle(self, *args, **options):
        pass
