import requests
from accesos.models import Person, Group, LogUpdate, TokenID
from django.conf import settings
from django.core.management import call_command, CommandError

from accesos.functions import get_mufasa_data
from accesos.models import Parametro, Programa, Student

def update_api():
    url = settings.MUFASA_URL
    try:
        print("Updating api...")
        call_command("3_upd_estudiantes")
        data = ""

        print("Actualización exitosa:", data)
    except Exception as e:
        print(f"ERROR UPDATING API: {e}")