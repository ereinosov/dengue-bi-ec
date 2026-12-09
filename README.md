# dengue-bi-ec
BI de vigilancia y proyección del dengue en Ecuador. Proyecto de Inteligencia de Negocios, UTEQ.

Sistema que centraliza casos de dengue, clima e intervenciones preventivas por cantón y semana epidemiológica en una base PostgreSQL, alimentada con un proceso ETL en Python. Los datos son sintéticos y cada tabla declara su origen en el informe.

## Estructura

| Carpeta | Contenido | Estado |
|---|---|---|
| `bd/sql/` | Scripts SQL: crear base, esquema y prueba de integridad | Listo |
| `etl/` | Generación de datos, preprocesado y ETL en Python | Listo |
| `datos/` | `crudo/` (CSV), `json/` y `procesado/` (CSV limpios) | Listo |
| `docs/pfc/` | Contextualización y esquema relacional del proyecto | Listo |
| `docs/practica-ga/` | Informe de la Guía 2 (carga, preprocesado y ETL). ER conceptual y normalización | Parcial |

## Requisitos

- PostgreSQL 16 (probado con esa versión)
- DBeaver, o `psql`, para ejecutar los scripts

## Crear la base de datos

Ejecutar en este orden. En DBeaver, cada archivo como script completo (Alt+X) y con auto-commit activo.

1. `bd/sql/01_crear_base.sql`: conectado a la base `postgres`. Crea `dengue_db`.
2. `bd/sql/02_esquema.sql`: conectado a `dengue_db`. Crea el esquema `dengue` con 7 tablas. Se puede repetir, pero borra los datos existentes.
3. `bd/sql/03_prueba_integridad.sql`: conectado a `dengue_db`. Ejecuta 25 pruebas de llaves foráneas y restricciones, muestra el resultado y borra sus datos de prueba.

## Modelo

Cuatro tablas maestras (`canton`, `entidad_publica`, `clasificacion_caso`, `tipo_intervencion`) y tres transaccionales (`caso_dengue`, `registro_climatico`, `intervencion_preventiva`). El detalle está en `docs/pfc/Dengue_BI_Contexto_y_Esquema_v4.pdf`.

## Generar datos, preprocesar y cargar (Guía 2)

Requiere Python 3 y `pip install -r requirements.txt`. Ejecutar desde la raíz del repo, en este orden:

1. `python etl/generar_datos.py`: genera los datos sintéticos crudos (semilla 42) en `datos/crudo/` y `datos/json/`.
2. `python etl/preprocesado.py`: limpia los datos y escribe `datos/procesado/` y las tablas/gráficos de `docs/practica-ga/`.
3. `docker compose up -d`: levanta PostgreSQL 16 (puerto 5432) con la base `dengue_db` y el esquema `dengue`.
4. `python etl/etl_carga.py`: carga los 7 CSV procesados y verifica con `COUNT(*)`. Pide la clave o la lee de `PGPASSWORD`.
