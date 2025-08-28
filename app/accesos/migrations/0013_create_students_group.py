from django.db import migrations, models


def create_estudiantes_regulares_group(apps, schema_editor):
    Group = apps.get_model("accesos", "Group")
    Group.objects.get_or_create(
        name="Estudiantes DCC", defaults={"description": "Grupo de estudiantes regulares con codigo DCC o algun curso DCC"}
    )


class Migration(migrations.Migration):

    dependencies = [
        ("accesos", "0012_person_expiration_date"),
    ]

    operations = [
        migrations.RunPython(create_estudiantes_regulares_group),
    ]
