import logging
import traceback
from itertools import islice

import requests
from django.conf import settings

logger = logging.getLogger(__name__)


def _get_api_data(url, token):
    try:
        response = requests.get(url, headers={"Authorization": f"Bearer {token}"})
        if response.status_code == 200 and response.json():
            # print(f"get:api_data: {url} - ok")
            return response.json()
        else:
            print(f"get:api_data: {url} - nook - {response.status_code}")
    except Exception:
        print(f"get:api_data: {url} - nook - exception")
        print(traceback.format_exc())
    return {}


def _get_all_data(url, token):
    data = _get_api_data(url, token)

    if isinstance(data, list):
        return data

    results = data.get("results", [])
    while data.get("next"):
        data = _get_api_data(data["next"], token)
        results += data.get("results", [])
    return results


def get_mufasa_data(endpoint):
   return _get_all_data(settings.MUFASA_URL + endpoint, settings.MUFASA_TOKEN)


# # Versión Modificada para la Prueba Hardcode
# def get_mufasa_data(endpoint):
#     # credenciales
#     hardcoded_url = "https://puente.test.dcc.uchile.cl/mufasa/ucampus/api/fcfm_mufasa/"
#     hardcoded_token = "997db87638804dc2fb87c4994cc214758bc30182"

#     url_completa = hardcoded_url.strip("/") + "/" + endpoint.strip("/")
#     token = hardcoded_token
#     print("--- ¡ATENCIÓN! EJECUTANDO PRUEBA HARDCODE DE CREDENCIALES ---")

#     return _get_all_data(url_completa, token)


def grouper(iterable, n=100):
    yield from iter(lambda it=iter(iterable): list(islice(it, n)), [])
