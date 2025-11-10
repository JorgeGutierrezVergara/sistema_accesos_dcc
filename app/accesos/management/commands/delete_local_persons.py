"""
Comando para eliminar personas cargadas localmente (is_local=True)
Guardar en: app/accesos/management/commands/delete_local_persons.py
"""
from django.core.management.base import BaseCommand
from accesos.models import Person, TokenID


class Command(BaseCommand):
    help = "Elimina todas las personas con is_local=True (cargadas desde fixtures locales)"

    def add_arguments(self, parser):
        parser.add_argument(
            '--confirm',
            action='store_true',
            help='Confirmar eliminación sin pedir confirmación interactiva',
        )

    def handle(self, *args, **options):
        # Contar personas locales
        local_persons = Person.objects.filter(is_local=True)
        count = local_persons.count()

        if count == 0:
            self.stdout.write(self.style.SUCCESS("✅ No hay personas locales para eliminar"))
            return

        self.stdout.write(self.style.WARNING(f"⚠️  Se encontraron {count} personas locales"))
        
        # Mostrar algunas personas a eliminar
        self.stdout.write("\nEjemplos de personas a eliminar:")
        for person in local_persons[:5]:
            self.stdout.write(f"  - {person.name} ({person.RUT})")
        
        if count > 5:
            self.stdout.write(f"  ... y {count - 5} más")

        # Confirmar acción
        if not options['confirm']:
            confirm = input(f"\n¿Deseas eliminar estas {count} personas locales? (yes/no): ")
            if confirm.lower() not in ['yes', 'y', 'si', 's']:
                self.stdout.write(self.style.ERROR("❌ Operación cancelada"))
                return

        # Eliminar tokens asociados primero (por integridad referencial)
        tokens_count = TokenID.objects.filter(RUT__is_local=True).count()
        if tokens_count > 0:
            TokenID.objects.filter(RUT__is_local=True).delete()
            self.stdout.write(self.style.SUCCESS(f"🗑️  {tokens_count} tokens eliminados"))

        # Eliminar personas
        local_persons.delete()
        self.stdout.write(self.style.SUCCESS(f"✅ {count} personas locales eliminadas correctamente"))
        self.stdout.write(self.style.SUCCESS("Ahora solo quedarán las personas de la API Mufasa"))