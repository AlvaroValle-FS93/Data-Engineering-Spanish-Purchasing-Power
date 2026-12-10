import time
import logging
from datetime import datetime, timedelta
from etl_script import (
    extraer_clima_medio_peninsular,
    extraer_volumen_total_consumido,
    extraer_precio_de_la_luz,
    extraer_festivo
)
from db import crear_tabla, guardar_en_postgres

if __name__ == "__main__":
    crear_tabla()
    datos_historicos = []
    dias_semana = ['lunes', 'martes', 'miercoles', 'jueves', 'viernes', 'sabado', 'domingo']

    for i in range(7, 366):
        fecha_bruta = datetime.now() - timedelta(days=i)
        fecha_neta = fecha_bruta.strftime('%Y-%m-%d')

        try:
            datos_generales = {}
            datos_generales['fecha'] = fecha_neta
            datos_generales['dia'] = dias_semana[fecha_bruta.weekday()]

            temp_media, preci_media = extraer_clima_medio_peninsular(fecha_neta)
            datos_generales['temp_media'] = temp_media
            datos_generales['preci_media'] = preci_media

            datos_generales['consumo'] = extraer_volumen_total_consumido(fecha_neta)
            datos_generales['precio_medio_luz'] = extraer_precio_de_la_luz(fecha_neta)
            datos_generales['es_festivo'] = extraer_festivo(fecha_neta)

            # Solo guarda si ninguna API devolvió None ese día
            if all(v is not None for v in datos_generales.values()):
                guardar_en_postgres(datos_generales)
                datos_historicos.append(datos_generales)
            else:
                logging.warning(f"Día {fecha_neta} incompleto, no se guarda en BBDD.")

        except Exception as e:
            logging.error(f"Error procesando el día histórico {fecha_neta}: {e}")

        # Pausa obligatoria para no saturar las APIs
        time.sleep(10)

    logging.info(f"Carga histórica finalizada. Total de días guardados: {len(datos_historicos)}")
