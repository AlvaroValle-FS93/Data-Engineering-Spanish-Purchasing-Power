import pandas as pd
import requests
import urllib3
from datetime import datetime, timedelta
import json
import logging

urllib3.disable_warnings(urllib3.exceptions.InsecureRequestWarning)

# Configuración del archivo de log

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler("etl_energia.log", encoding="utf-8"),
        logging.StreamHandler()
    ]
)

logging.info('Creación del archivo de logs terminada con éxito')

# Creación del diccionario donde vamos a guardar los datos

datos_generales = {}

# Calculamos la hora de inicio, la pasamos con formato de milisegundos a formato sin milisegundos. La API no da info de los últimos 3 días, si se lanza por las mañanas/madrugada meor poner 5 días, si es por la tarde/noche 4 días

logging.info('Calculando la fecha...')

fecha_bruta = datetime.now() - timedelta(days=6)
fecha_neta = fecha_bruta.strftime('%Y-%m-%d')

logging.info(f'Fecha calculada {fecha_neta}')

# Añadimos la fecha al diccionario

logging.info(f'Añadiendo la fecha neta al diccionario de datos: {datos_generales}')

datos_generales['fecha'] = fecha_neta

logging.info(f'Adición de la fecha {fecha_neta} al diccionario de datos {datos_generales}')

# Calculamos a partir de la fecha el día

dias_semana = ['lunes', 'martes', 'miercoles', 'jueves', 'viernes', 'sabado', 'domingo']

logging.info('Calculando el día a partir de la fecha...')

nombre_dia = dias_semana[fecha_bruta.weekday()]

logging.info(f'Día calculado a partir de la fecha: {nombre_dia}')

logging.info(f'Añadiendo el día al diccionario de datos: {datos_generales}')

datos_generales['dia'] = nombre_dia

logging.info(f'Adición del día realizada con éxito en el diccionario de datos {datos_generales}')

# Parte en la que extraemos la temperatura y precipitaciones medias en 5 puntos de españa

def extraer_clima_medio_peninsular(fecha_neta):

  url = f'https://api.open-meteo.com/v1/forecast?latitude=40.4168,41.3851,37.3891,39.4699,43.3623&longitude=-3.7038,2.1734,-5.9845,-0.3763,-8.4115&start_date={fecha_neta}&end_date={fecha_neta}&daily=temperature_2m_mean,precipitation_sum&timezone=Europe/Madrid'

  logging.info(f'Extrayendo datos de la API del clima para el día {fecha_neta}')

  r_sucio = requests.get(url)
  r = r_sucio.json()

  lista_temp = []
  lista_preci = []

  for item in r:
    lista_temp.append(item['daily']['temperature_2m_mean'][0])
    lista_preci.append(item['daily']['precipitation_sum'][0])

  media_temp = sum(lista_temp) / len(lista_temp)
  media_preci = sum(lista_preci) / len(lista_preci)

  return media_temp, media_preci

# Añadimos la temperatura y precipitaciones medias al diccionario de datos general

temp_media, preci_media = extraer_clima_medio_peninsular(fecha_neta)

datos_generales['temp_media'] = temp_media
datos_generales['preci_media'] = preci_media

# Parte en la que extraemos el consumo total de españa

def extraer_volumen_total_consumido(fecha_neta):

  url = f'https://apidatos.ree.es/es/datos/demanda/evolucion?start_date={fecha_neta}T00:00&end_date={fecha_neta}T23:59&time_trunc=day&geo_trunc=electric_system&geo_limit=peninsular&geo_ids=8741'

  logging.info(f'Extrayendo datos de la API de la red eléctrica para el día {fecha_neta}')

  try:

    r = requests.get(url)
    datos = r.json()
    # print(json.dumps(datos, indent=4, ensure_ascii=False))

    consumo = datos['included'][0]['attributes']['values'][0]['value']

    mensaje = f'Extracción de datos terminada con éxito, consumo para el día {fecha_neta}: {consumo}'

    logging.info(mensaje)
    
    return consumo
  
  except requests.exceptions.RequestException as e:
    
    error_servidor = f"Error de red o servidor en REE ({fecha_neta}): {e}"
        
    logging.info(error_servidor)
    
    return None

  except (KeyError, IndexError) as e:

    error_datos = f"El formato del JSON de REE ha cambiado ({fecha_neta}): {e}"
    
    logging.info(error_datos)
    
    return None

consumo = extraer_volumen_total_consumido(fecha_neta)

# Añadimos el valor que retorna la función al diccionario

logging.info(f'Añadiendo el consumo al diccionario de datos {datos_generales}')

datos_generales['consumo'] = consumo

logging.info(f'Adición del consumo eléctrico a los datos generales realizada con éxito: {datos_generales}')

print(datos_generales)
