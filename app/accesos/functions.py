import logging
import traceback

import requests
from django.conf import settings

logger = logging.getLogger(__name__)


def _get_api_data(url, token):
    try:
        response = requests.get(url, headers={"Authorization": f"token {token}"})
        if response.status_code == 200 and response.json():
            logging.info(f"get:api_data: {url} - ok")
            return response.json()
        else:
            logging.error(f"get:api_data: {url} - nook - {response.status_code}")
    except Exception:
        logging.error(f"get:api_data: {url} - nook - exception")
        logging.error(traceback.format_exc())
    return {}


def _get_all_data(url, token):
    data = _get_api_data(url, token)
    results = data.get("results", [])
    while data.get("next"):
        data = _get_api_data(data["next"], token)
        results += data.get("results", [])
    return results


def get_mufasa_data(endpoint):
    return _get_all_data(settings.API_IMPORTER_MUFASA_URL + endpoint, settings.API_IMPORTER_MUFASA_TOKEN)


def get_personas_data(endpoint):
    return _get_all_data(settings.API_GESTION_PERSONAS_URL + endpoint, settings.API_GESTION_PERSONAS_TOKEN)
