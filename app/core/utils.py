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
        call_command("3_upd_estudiantes")
        data = ""

        print("Actualización exitosa:")
    except Exception as e:
        print(f"ERROR UPDATING API: {e}")

# def update_api():
#     # URL de la API de Mufasa (poné la real si la sabés)
#     url = "https://mufasa.dcc.uchile.cl/api/estudiantes"  #api

#     try:
#         response = requests.get(url)
#         response.raise_for_status()  # lanza error si hay problema de red o código no 200

#         estudiantes = response.json()
#         print(estudiantes)

#         # Filtrar alumnos con código DCC (por ejemplo: 33)
#         alumnos_dcc = [
#             estudiante for estudiante in estudiantes
#             if estudiante.get("codigo_carrera") == 0 #no se cual es el codigo de la carrera
#         ]

#         # Devolver los datos como JSON
#         return JsonResponse(alumnos_dcc, safe=False)

#     except requests.RequestException as e:
#         return JsonResponse({'error': 'No se pudo acceder a la API', 'detalles': str(e)}, status=500)