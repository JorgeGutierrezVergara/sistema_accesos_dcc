"""
Comando para eliminar TODAS las personas de la base de datos
Guardar en: app/accesos/management/commands/delete_all_persons.py
"""
from django.core.management.base import BaseCommand
from accesos.models import Person, Student, TokenID


class Command(BaseCommand):
    help = "Elimina TODAS las personas y estudiantes de la base de datos"

    def add_arguments(self, parser):
        parser.add_argument(
            "--confirm",
            action="store_true",
            help="Confirmar eliminación sin pedir confirmación interactiva",
        )

    def handle(self, *args, **options):
        # Contar personas y estudiantes
        persons_count = Person.objects.count()
        students_count = Student.objects.count()
        tokens_count = TokenID.objects.count()
        
        total = persons_count + students_count

        if total == 0:
            self.stdout.write(self.style.SUCCESS("✅ No hay personas ni estudiantes en la base de datos"))
            return

        self.stdout.write(self.style.WARNING(f"⚠️  ATENCIÓN: Esta operación eliminará:"))
        self.stdout.write(f"  - {persons_count} personas (Person)")
        self.stdout.write(f"  - {students_count} estudiantes (Student)")
        self.stdout.write(f"  - {tokens_count} tokens RFID")

        # Mostrar algunos ejemplos
        self.stdout.write("\nEjemplos de registros a eliminar:")
        for person in Person.objects.all()[:3]:
            self.stdout.write(f"  - Person: {person.name} ({person.RUT})")
        for student in Student.objects.all()[:3]:
            self.stdout.write(f"  - Student: {student.name} ({student.RUT})")

        # Confirmar acción
        if not options["confirm"]:
            confirm = input(f"\n⚠️  ¿Deseas eliminar TODOS estos registros? (yes/no): ")
            if confirm.lower() not in ["yes", "y"]:
                self.stdout.write(self.style.ERROR("❌ Operación cancelada"))
                return

        # Eliminar en orden (por integridad referencial)
        TokenID.objects.all().delete()
        self.stdout.write(self.style.SUCCESS(f"🗑️  {tokens_count} tokens eliminados"))
        
        Person.objects.all().delete()
        self.stdout.write(self.style.SUCCESS(f"🗑️  {persons_count} personas eliminadas"))
        
        Student.objects.all().delete()
        self.stdout.write(self.style.SUCCESS(f"🗑️  {students_count} estudiantes eliminados"))

        self.stdout.write(self.style.SUCCESS("\n✅ Base de datos limpiada correctamente"))
        self.stdout.write("💡 Ahora puedes ejecutar '3_upd_estudiantes' para cargar desde la API")