# Energy Insights Spain

**Proyecto de Ingeniería de Datos para la extracción, transformación e integración de datos de consumo eléctrico y meteorológicos en España.**

## 1. Descripción del proyecto

Energy Insights Spain es un proyecto de Ingeniería de Datos cuyo objetivo es recopilar, procesar e integrar información meteorológica y del sector eléctrico procedente de diferentes fuentes externas.

El proyecto construye un conjunto de datos diario que permite analizar la posible relación entre las condiciones meteorológicas, la demanda eléctrica y el precio de la electricidad en España.

Para ello, se han desarrollado pipelines ETL en Python que extraen información de diferentes APIs, procesan y transforman los datos, integran las distintas fuentes utilizando la fecha como clave común y almacenan los resultados en una base de datos PostgreSQL.

El proceso está automatizado para incorporar nuevos registros diariamente.

## 2. Objetivo y contexto

Las condiciones meteorológicas pueden influir en el consumo y la demanda de electricidad. Las variaciones de temperatura, las precipitaciones y los patrones estacionales pueden afectar al uso de energía.

Por otra parte, la demanda eléctrica y otras condiciones del mercado pueden influir en los precios de la electricidad.

El objetivo de este proyecto es centralizar estas variables en un único conjunto de datos estructurado para facilitar su análisis y estudiar posibles correlaciones entre ellas.

Además, la información recopilada servirá como base para futuros análisis y posibles modelos de Machine Learning.

## 3. Fuentes de datos

El pipeline integra información procedente de distintas fuentes externas.

| Conjunto de datos | Descripción |
|---|---|
| Temperatura | Temperatura media diaria de cinco ciudades españolas: Valencia, Madrid, Barcelona, A Coruña y Sevilla. |
| Precipitaciones | Información meteorológica sobre precipitaciones. |
| Demanda eléctrica | Demanda nacional de electricidad, expresada en MW. |
| Precio de electricidad | Información sobre el precio diario de la electricidad. |
| Calendario | Fechas y días festivos. |

Las distintas fuentes se procesan de forma independiente y posteriormente se integran utilizando la fecha como identificador común.

## 4. Arquitectura del proyecto

La arquitectura actual sigue un flujo ETL compuesto por las siguientes etapas:

```text
          APIs externas
               |
               v
       Scripts ETL en Python
               |
               v
       Extracción de datos
               |
               v
    Limpieza y transformación
               |
               v
       Integración de datos
               |
               v
      Base de datos PostgreSQL
            (Supabase)
               |
               v
       Automatización diaria
        (GitHub Actions)
```

### Tecnologías utilizadas

- **Python:** desarrollo de los procesos ETL y tratamiento de datos.
- **APIs REST:** obtención de información de fuentes externas.
- **PostgreSQL:** almacenamiento estructurado de los datos.
- **Supabase:** alojamiento de la base de datos PostgreSQL.
- **GitHub Actions:** automatización y ejecución programada de los procesos.
- **Git y GitHub:** control de versiones y gestión del proyecto.

## 5. Procesos ETL

El proyecto cuenta con dos procesos ETL principales:

### ETL histórica

Este proceso obtiene y procesa información histórica de las distintas fuentes disponibles.

Su objetivo es construir el conjunto de datos inicial, integrando las variables meteorológicas, eléctricas y de calendario en registros diarios.

### ETL diaria

Este proceso obtiene la información más reciente de las distintas fuentes y genera un nuevo registro para incorporarlo a la base de datos.

De esta manera, el histórico se actualiza automáticamente sin necesidad de volver a ejecutar todo el proceso de extracción histórica.

### Flujo de procesamiento

1. Extracción de información mediante APIs externas.
2. Procesamiento de las respuestas recibidas.
3. Limpieza y estandarización de los datos.
4. Integración de las diferentes fuentes mediante la fecha.
5. Construcción de los registros diarios.
6. Inserción de los datos procesados en PostgreSQL.

## 6. Almacenamiento de datos

La información procesada se almacena en una base de datos PostgreSQL alojada en Supabase.

La base de datos centraliza los datos meteorológicos, la demanda eléctrica, los precios de la electricidad y la información del calendario.

Esto permite mantener un histórico estructurado y disponer de los datos para futuros análisis.

## 7. Automatización

La ejecución del proceso ETL diario está automatizada mediante GitHub Actions.

Esta automatización permite ejecutar periódicamente los scripts, obtener los datos más recientes y actualizar la base de datos sin intervención manual.

Además, GitHub Actions proporciona un historial de ejecuciones que facilita la supervisión de los procesos y la identificación de posibles errores.

## 8. Objetivos técnicos y competencias desarrolladas

Este proyecto permite aplicar diferentes conceptos fundamentales de Ingeniería de Datos:

- Consumo e integración de APIs REST.
- Desarrollo de pipelines ETL con Python.
- Extracción de datos de múltiples fuentes.
- Limpieza y transformación de información.
- Integración de conjuntos de datos heterogéneos.
- Almacenamiento en bases de datos relacionales.
- Automatización de procesos recurrentes.
- Construcción y mantenimiento de históricos de datos.

## 9. Mejoras futuras

El proyecto está planteado como una plataforma evolutiva a la que se irán incorporando nuevas tecnologías y funcionalidades.

Entre las mejoras previstas se encuentran:

- **Docker:** contenerización de los procesos ETL.
- **Apache Airflow:** orquestación y gestión de los pipelines.
- **dbt:** transformación y modelado de datos mediante SQL.
- **Data Quality:** implementación de controles de calidad y validación de datos.
- **AWS:** migración progresiva de la infraestructura a servicios cloud.
- **Monitoring & Logging:** mejora de la monitorización y gestión de errores.
- **Nuevas fuentes de datos:** incorporación de información adicional del sector energético y meteorológico.
- **Machine Learning:** desarrollo de modelos predictivos para estudiar la evolución del precio de la electricidad.

## 10. Estructura del repositorio

```text
energy-insights-spain/
│
├── etl/
│   ├── historical_etl.py
│   └── daily_etl.py
│
├── .github/
│   └── workflows/
│       └── daily_etl.yml
│
├── requirements.txt
├── .gitignore
└── README.md
```

*La estructura anterior es orientativa y deberá ajustarse a la organización real del repositorio.*

## 11. Ejecución del proyecto

Para ejecutar el proyecto localmente:

1. Clonar el repositorio.
2. Instalar las dependencias de Python.
3. Configurar las variables de entorno necesarias para acceder a las APIs y a la base de datos.
4. Ejecutar el proceso ETL correspondiente.

Las instrucciones detalladas de instalación y ejecución se ampliarán junto con la documentación de cada fuente de datos.

## 12. Estado del proyecto

El proyecto cuenta actualmente con los procesos de extracción histórica y actualización diaria, integración de las diferentes fuentes y almacenamiento en PostgreSQL, además de la automatización mediante GitHub Actions.

Se encuentra en desarrollo continuo y está diseñado para incorporar progresivamente nuevas herramientas y funcionalidades de Ingeniería de Datos.