import time
import logging
from datetime import datetime, timedelta
from etl_script import (
    extraer_volumen_total_consumido,
    extraer_precio_de_la_luz,
    extraer_festivo
)
from db import crear_tabla, guardar_en_postgres
import requests
from collections import defaultdict

def extraer_datos_meteorologicos_historicos(fecha_i, fecha_f):
    """
    Descarga el histórico de las 5 ciudades de una vez y calcula 
    la media peninsular diaria de temperatura y precipitación por fecha.
    """
    url = f'https://archive-api.open-meteo.com/v1/archive?latitude=43.3623,37.3891,39.4699,40.4168,41.3874&longitude=-8.4115,-5.9845,-0.3763,-3.7038,2.1686&start_date={fecha_i}&end_date={fecha_f}&daily=temperature_2m_mean,precipitation_sum&timezone=Europe/Madrid'
    
    try:
        r = requests.get(url, timeout=30)
        data = r.json()

        if isinstance(data, dict) and data.get("error"):
            logging.error(f"Error de Open-Meteo: {data.get('reason')}")
            return {}

        if isinstance(data, dict):
            data = [data]

        # Estructura para agrupar los valores de las 5 ciudades por fecha
        # {'2025-12-08': {'temps': [...], 'precis': [...]}, ...}
        datos_por_fecha = defaultdict(lambda: {'temps': [], 'precis': []})

        # Recorremos cada ciudad de la respuesta
        for bloque_ciudad in data:
            daily_data = bloque_ciudad.get('daily', {})
            fechas = daily_data.get('time', [])
            temperaturas = daily_data.get('temperature_2m_mean', [])
            precipitaciones = daily_data.get('precipitation_sum', [])

            # Agrupamos los datos diarios de esta ciudad en su fecha correspondiente
            for fecha, temp, preci in zip(fechas, temperaturas, precipitaciones):
                if temp is not None:
                    datos_por_fecha[fecha]['temps'].append(temp)
                if preci is not None:
                    datos_por_fecha[fecha]['precis'].append(preci)

        # Calculamos la media peninsular final para cada fecha
        medias_peninsulares = {}
        for fecha, valores in datos_por_fecha.items():
            if valores['temps'] and valores['precis']:
                media_temp = sum(valores['temps']) / len(valores['temps'])
                media_preci = sum(valores['precis']) / len(valores['precis'])
                
                medias_peninsulares[fecha] = {
                    'temp_media': round(media_temp, 2),
                    'preci_media': round(media_preci, 2)
                }

        return medias_peninsulares

    except requests.exceptions.RequestException as e:
        logging.info(f"Error de red en open-meteo ({fecha_i} - {fecha_f}): {e}")
        return {}
    except (KeyError, IndexError, TypeError) as e:
        logging.info(f"Error procesando JSON de open-meteo ({fecha_i} - {fecha_f}): {e}")
        return {}


# ------------------------------------------------
# ----------- EJECUCIÓN DEL SCRIPT ---------------
# ------------------------------------------------

if __name__ == "__main__":
    crear_tabla()
    datos_historicos = []
    dias_semana = ['lunes', 'martes', 'miercoles', 'jueves', 'viernes', 'sabado', 'domingo']

    # 1. Definimos el rango histórico completo
    fecha_fin = (datetime.now() - timedelta(days=7)).strftime('%Y-%m-%d')
    fecha_inicio = (datetime.now() - timedelta(days=365)).strftime('%Y-%m-%d')

    logging.info(f"Iniciando descarga masiva de clima desde {fecha_inicio} hasta {fecha_fin}...")

    # 2. Descargamos todo el diccionario peninsular de golpe (1 sola llamada a la API)
    clima_historico = extraer_datos_meteorologicos_historicos(fecha_inicio, fecha_fin)

    logging.info(f"Clima histórico descargado. Cruzando con luz, consumo y festivos...")

    # 3. Bucle diario para cruzar los datos en memoria y guardarlos en Supabase
    for i in range(7, 366):
        fecha_bruta = datetime.now() - timedelta(days=i)
        fecha_neta = fecha_bruta.strftime('%Y-%m-%d')

        try:
            datos_generales = {}
            datos_generales['fecha'] = fecha_neta
            datos_generales['dia'] = dias_semana[fecha_bruta.weekday()]

            # 4. Recuperamos la media peninsular de esa fecha exacta desde la memoria
            clima_dia = clima_historico.get(fecha_neta, {})
            datos_generales['temp_media'] = clima_dia.get('temp_media')
            datos_generales['preci_media'] = clima_dia.get('preci_media')

            # Extraemos el resto de fuentes
            datos_generales['consumo'] = extraer_volumen_total_consumido(fecha_neta)
            datos_generales['precio_medio_luz'] = extraer_precio_de_la_luz(fecha_neta)
            datos_generales['es_festivo'] = extraer_festivo(fecha_neta)

            # Solo guarda si ninguna fuente devolvió None ese día
            if all(v is not None for v in datos_generales.values()):
                guardar_en_postgres(datos_generales)
                datos_historicos.append(datos_generales)
            else:
                logging.warning(f"Día {fecha_neta} incompleto, no se guarda en BBDD.")

        except Exception as e:
            logging.error(f"Error procesando el día histórico {fecha_neta}: {e}")

        # Pausa para las APIs restantes
        time.sleep(5)

    logging.info(f"Carga histórica finalizada. Total de días guardados: {len(datos_historicos)}")