import os
import logging
import psycopg2
from dotenv import load_dotenv

load_dotenv()

# Recoge cualquier URL configurada (en local o en GitHub Actions)
URLS_BD = [url for url in [os.getenv("DB_URL"), os.getenv("DB_URL_LOCAL"), os.getenv("DB_URL_SUPABASE")] if url]

def crear_tabla():
    query = """
        CREATE TABLE IF NOT EXISTS energia_diaria (
            fecha DATE PRIMARY KEY,
            dia VARCHAR(15) NOT NULL,
            temp_media NUMERIC(5,2),
            preci_media NUMERIC(6,2),
            consumo NUMERIC(12,2),
            precio_medio_luz NUMERIC(8,2),
            es_festivo INTEGER NOT NULL
        );
    """
    for url in URLS_BD:
        try:
            with psycopg2.connect(url) as conn:
                with conn.cursor() as cur:
                    cur.execute(query)
            logging.info("Tabla 'energia_diaria' verificada o creada con éxito.")
        except Exception as e:
            logging.error(f"Error al crear la tabla en PostgreSQL: {e}")

def guardar_en_postgres(datos_generales):
    query = """
        INSERT INTO energia_diaria (
            fecha, dia, temp_media, preci_media, consumo, precio_medio_luz, es_festivo
        )
        VALUES (
            %(fecha)s, %(dia)s, %(temp_media)s, %(preci_media)s, %(consumo)s, %(precio_medio_luz)s, %(es_festivo)s
        )
        ON CONFLICT (fecha) DO UPDATE SET
            dia = EXCLUDED.dia,
            temp_media = EXCLUDED.temp_media,
            preci_media = EXCLUDED.preci_media,
            consumo = EXCLUDED.consumo,
            precio_medio_luz = EXCLUDED.precio_medio_luz,
            es_festivo = EXCLUDED.es_festivo;
    """
    for url in URLS_BD:
        try:
            with psycopg2.connect(url) as conn:
                with conn.cursor() as cur:
                    cur.execute(query, datos_generales)
            logging.info(f"Datos del {datos_generales['fecha']} guardados en PostgreSQL con éxito.")
        except Exception as e:
            logging.error(f"Error al guardar en PostgreSQL: {e}")