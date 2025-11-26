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

def grouper(iterable, n=100):
    yield from iter(lambda it=iter(iterable): list(islice(it, n)), [])


def get_tui_rfid_code(rut_sin_dv):
    """
    Obtiene el código RFID de la TUI de una persona desde la API de la U.
    
    Args:
        rut_sin_dv (str): RUT sin dígito verificador, con ceros adelante (ej: "0212049913")
    
    Returns:
        str: Código RFID (codigo_sisib) o None si no se encuentra
    """
    # Asegurarse de que el RUT tenga 10 dígitos con ceros adelante
    rut_formatted = str(rut_sin_dv).zfill(10)
    
    url = f'https://api-test.uchile.cl/v1/tui-tarjetas?rut="{rut_formatted}"'
    
    headers = {
        'AppKey': 'GwQUVaNmvvxnhdO',
        'Origin': 'https://appexternal-example-desa.uchile.cl',
        'cache-control': 'no-cache'
    }
    
    try:
        response = requests.get(url, headers=headers, timeout=10)
        
        if response.status_code == 200:
            data = response.json()
            
            # Navegar por la estructura de respuesta
            tarjetas = data.get('data', {}).get('getRowsTarjeta', {}).get('tarjeta', [])
            
            if tarjetas and len(tarjetas) > 0:
                # Buscar tarjeta activa
                for tarjeta in tarjetas:
                    if tarjeta.get('estado') == '1':  # Estado activo
                        codigo_sisib = tarjeta.get('codigo_sisib')
                        if codigo_sisib:
                            return codigo_sisib
                
                # Si no hay activa, retornar la primera
                return tarjetas[0].get('codigo_sisib')
            
            return None
            
        else:
            logger.warning(f"API TUI retornó status {response.status_code} para RUT {rut_formatted}")
            return None
            
    except requests.Timeout:
        logger.error(f"Timeout al consultar API TUI para RUT {rut_formatted}")
        return None
    except Exception as e:
        logger.error(f"Error al consultar API TUI para RUT {rut_formatted}: {e}")
        return None


def get_tui_rfid_codes_batch(rut_completo, delay=0.1):
    """
    Obtiene códigos RFID de TUIs para múltiples RUTs.
    
    Args:
        ruts_sin_dv (list): Lista de RUTs sin dígito verificador
        delay (float): Segundos de espera entre requests para rate limiting
    
    Returns:
        dict: Diccionario {rut: codigo_rfid}
    """
    import time
    
    resultado = {}
    total = len(rut_completo)
    
    for i, rut in enumerate(rut_completo, 1):
        print(f"  Consultando TUI {i}/{total}...", end=" ")
        
        codigo = get_tui_rfid_code(rut)
        
        if codigo:
            resultado[rut] = codigo
            print(f"✓ {codigo}")
        else:
            print("✗ No encontrada")
        
        # Rate limiting
        if i < total:
            time.sleep(delay)
    
    return resultado

