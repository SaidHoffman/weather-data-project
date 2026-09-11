# Weather Data Pipeline — ELT con Airflow, dbt y Superset

![Python](https://img.shields.io/badge/Python-3776AB?style=flat-square&logo=python&logoColor=white)
![Apache Airflow](https://img.shields.io/badge/Airflow-017CEE?style=flat-square&logo=apacheairflow&logoColor=white)
![dbt](https://img.shields.io/badge/dbt-FF694B?style=flat-square&logo=dbt&logoColor=white)
![PostgreSQL](https://img.shields.io/badge/PostgreSQL-4169E1?style=flat-square&logo=postgresql&logoColor=white)
![Superset](https://img.shields.io/badge/Superset-20A6C9?style=flat-square&logo=apache&logoColor=white)
![Docker](https://img.shields.io/badge/Docker-2496ED?style=flat-square&logo=docker&logoColor=white)

Pipeline **ELT** de extremo a extremo y 100 % contenedorizado: ingiere el clima actual de Nueva York desde la **API de Weatherstack**, lo carga crudo en **PostgreSQL**, lo transforma con **dbt** y lo visualiza en **Apache Superset**. **Apache Airflow** orquesta todo el flujo.

---

## Arquitectura

```mermaid
flowchart LR
    API["API Weatherstack<br/>(clima actual)"] -->|"PythonOperator<br/>ingest_data_task"| RAW[("PostgreSQL<br/>dev.raw_weather_data")]
    RAW -->|"DockerOperator<br/>dbt run"| STG["stg_weather_data<br/>(deduplicación)"]
    STG --> REP["weather_report"]
    REP --> AVG["daily_average"]
    REP --> SS["Apache Superset<br/>dashboards"]
    AVG --> SS
    AF(["Apache Airflow<br/>weather_data_dbt_orchestrator"]) -.orquesta.-> API
```

1. **Extract + Load:** `api_requests/insert_records.py` consulta la API y guarda cada lectura en `dev.raw_weather_data`.
2. **Transform:** dbt construye los modelos de staging y marts dentro de PostgreSQL.
3. **Visualización:** Superset se conecta a los marts para dashboards de series de tiempo.

## Servicios (Docker Compose)

| Servicio | Imagen | Puerto local | Rol |
|----------|--------|--------------|-----|
| `db` | `postgres:14` | `5000` | Warehouse y metadatos de Airflow/Superset |
| `af` | `apache/airflow:3.2.1` | `8080` | Orquestación (`airflow standalone`) |
| `dbt` | `dbt-postgres:1.9` | — | Transformaciones |
| `superset` | `apache/superset:3.0.0` | `8081` | Dashboards |
| `redis` | `redis:7` | `6379` | Caché de Superset |

## Modelos dbt

| Modelo | Capa | Descripción |
|--------|------|-------------|
| `stg_weather_data` | staging | Elimina duplicados con `ROW_NUMBER()` y convierte `inserted_at` a hora local usando el `utc_offset`. |
| `weather_report` | mart | Tabla limpia de lecturas: ciudad, temperatura, descripción, viento y hora local. |
| `daily_average` | mart | Promedios diarios de temperatura y velocidad del viento por ciudad. |

## Cómo ejecutarlo

**Requisitos:** Docker Desktop (con WSL 2 en Windows) y una API key gratuita de [Weatherstack](https://weatherstack.com).

```bash
git clone https://github.com/SaidHoffman/weather-data-project.git
cd weather-data-project

# 1. Configura tu API key
cp .env.example .env        # y edita WEATHERSTACK_API_KEY

# 2. Configura Superset: crea docker/.env con las variables que lee
#    docker/superset_config.py (DATABASE_*, EXAMPLES_*, REDIS_*)

# 3. Levanta todo
docker compose up -d
```

- Airflow: <http://localhost:8080> → activa el DAG `weather_data_dbt_orchestrator`.
- Superset: <http://localhost:8081>

> **Nota:** el `DockerOperator` de `airflow/dags/orchestrator.py` monta el proyecto dbt con rutas absolutas. Ajústalas a la ubicación de tu clon antes de activar el DAG.

## Estructura

```
weather-data-project/
├── airflow/dags/orchestrator.py     # DAG: ingesta → dbt run
├── api_requests/
│   ├── api_request.py               # Cliente de la API de Weatherstack
│   └── insert_records.py            # Carga a PostgreSQL (raw)
├── dbt/
│   ├── profiles.yml
│   └── my_project/models/
│       ├── sources/sources.yml
│       ├── staging/stg_weather_data.sql
│       └── mart/{weather_report,daily_average}.sql
├── docker/                          # Configuración de Superset
├── postgres/                        # Scripts de inicialización de bases
└── docker-compose.yaml
```

## Siguientes pasos

- Agregar pruebas de dbt (`not_null`, `unique`, `accepted_values`) en staging.
- Parametrizar ciudades y rutas del DAG con variables de Airflow.
- Hacer la carga incremental (`materialized='incremental'`) en lugar de tablas completas.

---

**Autor:** [Said Sigala Morales](https://github.com/SaidHoffman) · [Portafolio](https://said-sigala.netlify.app/) · [LinkedIn](https://www.linkedin.com/in/saidsigala)
