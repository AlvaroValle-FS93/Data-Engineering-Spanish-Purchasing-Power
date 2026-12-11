# Energy Insights Spain

**A Data Engineering project integrating electricity consumption, energy prices and weather data in Spain.**

## 1. Project Overview

Energy Insights Spain is a Data Engineering project designed to collect, process and integrate meteorological and electricity-related data from different external sources.

The main objective is to build a structured daily dataset that allows us to explore potential relationships between weather conditions, electricity demand and energy prices in Spain.

The project uses automated ETL pipelines to retrieve data from external APIs, clean and transform the information, combine datasets using a common date key, and store the resulting records in a PostgreSQL database.

## 2. Business Problem

Weather conditions can influence electricity consumption and energy demand. Temperature variations, precipitation and seasonal patterns may affect electricity usage, while demand and other market conditions can influence electricity prices.

This project aims to create a centralized dataset that brings these different variables together, making it easier to analyse their relationships over time.

The resulting dataset can also serve as a foundation for future analytical applications and machine learning models.

## 3. Data Sources

The pipeline integrates information from several external sources.

| Dataset | Description |
|---|---|
| Weather data | Daily average temperature for five Spanish cities: Valencia, Madrid, Barcelona, A Coruña and Seville. |
| Precipitation | Daily precipitation information. |
| Electricity demand | National electricity demand, measured in MW. |
| Electricity prices | Daily electricity market price information. |
| Calendar data | Dates and public holidays. |

Each dataset is retrieved independently and integrated using the corresponding date.

*Note: Specific API providers and endpoints will be documented here.*

## 4. Architecture

The current architecture follows a straightforward ETL workflow:

```text
External APIs
     |
     v
Python ETL Scripts
     |
     v
Data Extraction
     |
     v
Data Cleaning & Transformation
     |
     v
Data Integration
     |
     v
PostgreSQL Database (Supabase)
     |
     v
Daily Automated Execution
(GitHub Actions)
```

### Technology Stack

- **Python:** Data extraction, processing and ETL logic.
- **REST APIs:** External data collection.
- **PostgreSQL:** Relational database for structured data storage.
- **Supabase:** Hosted PostgreSQL database.
- **GitHub Actions:** Automated pipeline execution and scheduling.
- **Git & GitHub:** Version control and project management.

## 5. ETL Process

The project contains two main ETL processes.

### Historical ETL

The historical pipeline retrieves and processes historical information from the available sources.

Its purpose is to build the initial dataset, combining the different variables into a unified daily record.

### Daily ETL

The daily pipeline retrieves the latest available information and adds a new record to the database.

This allows the dataset to grow automatically over time without having to execute the historical extraction again.

### Data Processing

The ETL processes include:

1. Extracting information from external APIs.
2. Processing the retrieved responses.
3. Cleaning and standardising the data.
4. Integrating datasets using the date as a common key.
5. Preparing the final daily records.
6. Inserting the processed data into PostgreSQL.

## 6. Database

The processed information is stored in a PostgreSQL database hosted on Supabase.

The database provides a centralized and structured location for the integrated daily dataset.

The resulting records combine meteorological, electricity demand, electricity price and calendar information.

*The final database schema and column definitions will be documented here.*

## 7. Automation

The daily ETL process is automated using GitHub Actions.

This allows the pipeline to execute periodically without manual intervention, retrieve new information and update the database.

GitHub Actions also provides an execution history that can be used to review pipeline runs and identify failures.

## 8. Project Goals

The project demonstrates practical Data Engineering concepts, including:

- Working with external REST APIs.
- Building ETL pipelines using Python.
- Integrating data from multiple independent sources.
- Cleaning and transforming structured data.
- Designing a relational data storage solution.
- Automating recurring data workflows.
- Maintaining a historical dataset.

## 9. Future Improvements

The project will be progressively extended to incorporate additional Data Engineering technologies and practices.

Planned improvements include:

- Docker containerisation.
- Apache Airflow for workflow orchestration.
- dbt for SQL-based transformations and data modelling.
- Data quality checks and pipeline validation.
- AWS cloud infrastructure.
- Improved logging, monitoring and error handling.
- Additional energy and meteorological data sources.
- Machine Learning models for electricity price forecasting.

These improvements will transform the initial ETL pipeline into a more comprehensive Data Engineering platform.

## 10. Repository Structure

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

*The repository structure above is illustrative and should be adjusted to match the actual project.*

## 11. Disclaimer

This project is developed for educational and portfolio purposes. It is an evolving Data Engineering project, with the goal of progressively incorporating additional technologies, improving its architecture and expanding its analytical capabilities.