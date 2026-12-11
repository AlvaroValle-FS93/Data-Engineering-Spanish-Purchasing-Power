import pandas as pd
import requests
import urllib3
from datetime import datetime, timedelta
import json
import logging
from db import crear_tabla, guardar_en_postgres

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

# Función para la extracción de la temperatura y precipitaciones media en España para un día determinado

def extraer_clima_medio_peninsular(fecha):

  url = f'https://api.open-meteo.com/v1/forecast?latitude=40.4168,41.3851,37.3891,39.4699,43.3623&longitude=-3.7038,2.1734,-5.9845,-0.3763,-8.4115&start_date={fecha}&end_date={fecha}&daily=temperature_2m_mean,precipitation_sum&timezone=Europe/Madrid'

  logging.info(f'Inicio de extracción de datos climatológicos para el día {fecha} ...')

  try:
  
    r_sucio = requests.get(url, timeout=15)

    r = r_sucio.json()

    lista_temp = []
    lista_preci = []

    for item in r:
      lista_temp.append(item['daily']['temperature_2m_mean'][0])
      lista_preci.append(item['daily']['precipitation_sum'][0])

    media_temp = sum(lista_temp) / len(lista_temp)
    media_preci = sum(lista_preci) / len(lista_preci)

    logging.info(f'Extracción de datos meteorológicos realizada con éxito para el día {fecha}')

    return media_temp, media_preci

  except requests.exceptions.RequestException as e:
      
      error_servidor = f"Error de red o servidor en open-meteo ({fecha}): {e}"
          
      logging.info(error_servidor)
      
      return None, None

  except (KeyError, IndexError) as e:
  
      error_datos = f"El formato del JSON de open meteo ha cambiado ({fecha}): {e}"
      
      logging.info(error_datos)
      
      return None, None

# Función para la extracción del consumo total de España de energía para un día concreto

def extraer_volumen_total_consumido(fecha):

  url = f'https://apidatos.ree.es/es/datos/demanda/evolucion?start_date={fecha}T00:00&end_date={fecha}T23:59&time_trunc=day&geo_trunc=electric_system&geo_limit=peninsular&geo_ids=8741'

  logging.info(f'Inicio de extracción de datos de consumo para el día {fecha} ...')

  try:

    r = requests.get(url, timeout=15)
    datos = r.json()
    # print(json.dumps(datos, indent=4, ensure_ascii=False))

    consumo = datos['included'][0]['attributes']['values'][0]['value']

    logging.info(f'Extracción de datos de consumo realizada con éxito para el día {fecha}')
    
    return consumo
  
  except requests.exceptions.RequestException as e:
    
    error_servidor = f"Error de red o servidor en REE ({fecha}): {e}"
        
    logging.info(error_servidor)
    
    return None

  except (KeyError, IndexError) as e:

    error_datos = f"El formato del JSON de REE ha cambiado ({fecha}): {e}"
    
    logging.info(error_datos)
    
    return None

# Función para la extracción del precio de la luz para un determinado día

def extraer_precio_de_la_luz(fecha):

  lista_precios = []

  url = f'https://apidatos.ree.es/es/datos/mercados/precios-mercados-tiempo-real?start_date={fecha}T00:00&end_date={fecha}T23:59&time_trunc=hour'

  logging.info(f'Inicio de extracción de datos de precio de la luz para el día {fecha} ...')

  try:

    r = requests.get(url, timeout=15)

    datos = r.json()

    for element in datos['included'][0]['attributes']['values']:
      lista_precios.append(element['value'])

    media_luz = round(sum(lista_precios) / len(lista_precios), 2)

    logging.info(f'Extracción de datos de precio de la luz realizada con éxito para el día {fecha}')

    return media_luz

  except requests.exceptions.RequestException as e:
      
    error_servidor = f"Error de red o servidor en REE ({fecha}): {e}"
          
    logging.info(error_servidor)
      
    return None
  
  except (KeyError, IndexError) as e:
  
    error_datos = f"El formato del JSON de REE ha cambiado ({fecha}): {e}"
      
    logging.info(error_datos)
      
    return None

# Función para la extracción de las festividades en españa

def extraer_festivo(fecha):

  anio = fecha[:4]

  url = f'https://date.nager.at/api/v3/PublicHolidays/{anio}/ES'

  logging.info(f'Incio de extracción de datos de festividades para el día {fecha} ...')

  try: 
    r = requests.get(url, timeout=15)

    datos = r.json()

    for element in datos:
      if element['date'] == fecha and element['global'] is True:
        return 1

    logging.info(f'Extracción de datos de festividades realizada con éxito para el día {fecha}')

    return 0

  except requests.exceptions.RequestException as e:
    
    error_servidor = f"Error de red o servidor en REE ({fecha}): {e}"
        
    logging.info(error_servidor)
    
    return None

  except (KeyError, IndexError) as e:

    error_datos = f"El formato del JSON de REE ha cambiado ({fecha}): {e}"
    
    logging.info(error_datos)
    
    return None

# --------------------------------------------------------------------
# --------------------------------------------------------------------
# --------------------- Ejecución del script -------------------------
# --------------------------------------------------------------------
# --------------------------------------------------------------------

if __name__ == "__main__":

  datos_generales = {}

  fecha_bruta = datetime.now() - timedelta(days=7)
  fecha_neta = fecha_bruta.strftime('%Y-%m-%d')

  datos_generales['fecha'] = fecha_neta

  dias_semana = ['lunes', 'martes', 'miercoles', 'jueves', 'viernes', 'sabado', 'domingo']

  nombre_dia = dias_semana[fecha_bruta.weekday()]

  datos_generales['dia'] = nombre_dia

  temp_media, preci_media = extraer_clima_medio_peninsular(fecha_neta)

  datos_generales['temp_media'] = temp_media
  datos_generales['preci_media'] = preci_media

  consumo = extraer_volumen_total_consumido(fecha_neta)

  datos_generales['consumo'] = consumo

  precio_luz = extraer_precio_de_la_luz(fecha_neta)

  datos_generales['precio_medio_luz'] = precio_luz

  es_festivo = extraer_festivo(fecha_neta)

  datos_generales['es_festivo'] = es_festivo
  
  print(datos_generales)

  crear_tabla()

  guardar_en_postgres(datos_generales)