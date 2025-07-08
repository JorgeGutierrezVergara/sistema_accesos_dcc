import requests
from accesos.models import Person, Group, LogUpdate, TokenID
from django.conf import settings
from django.core.management import call_command, CommandError
from django.http import JsonResponse

from accesos.functions import get_mufasa_data
from accesos.models import Parametro, Programa, Student

def update_api():
    url = settings.MUFASA_URL
    try:
        print("Updating api...")
        call_command("1_upd_periodo_activo")
        call_command("5_upd_programas")
        call_command("3_upd_estudiantes")
        call_command("6_upd_estudiantes_cursosDCC")

        print("Actualización exitosa:")
    except Exception as e:
        print(f"ERROR UPDATING API: {e}")