import pandas as pd
import requests
import urllib3
from datetime import datetime, timedelta
import json

urllib3.disable_warnings(urllib3.exceptions.InsecureRequestWarning)

# Calculamos la hora de inicio, la pasamos con formato de milisegundos a formato sin milisegundos. La API no da info de los últimos 3 días, si se lanza por las mañanas/madrugada meor poner 5 días, si es por la tarde/noche 4 días
fecha_bruta = datetime.now() - timedelta(days=5)
fecha_neta = fecha_bruta.strftime('%Y-%m-%d')

datos_generales = {}

def extraer_volumen_total_consumido(fecha_neta):

  url = f'https://apidatos.ree.es/es/datos/demanda/evolucion?start_date={fecha_neta}T00:00&end_date={fecha_neta}T23:59&time_trunc=day&geo_trunc=electric_system&geo_limit=peninsular&geo_ids=8741'

  try:

    r = requests.get(url)
    datos = r.json()
    # print(json.dumps(datos, indent=4, ensure_ascii=False))

    demanda_total = datos['included'][0]['attributes']['values'][0]['value']

    print(demanda_total)

    
    return demanda_total
  
  except requests.exceptions.RequestException as e:
    print(f"Error de red o servidor en REE ({fecha_neta}): {e}")
    return None

  except (KeyError, IndexError) as e:
    print(f"El formato del JSON de REE ha cambiado ({fecha_neta}): {e}")
    return None

# Añadimos el valor que retorna la función al diccionario
datos_generales['consumo'] = extraer_volumen_total_consumido(fecha_neta)