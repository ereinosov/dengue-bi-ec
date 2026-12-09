<div align="center">

# dengue-bi-ec

**Inteligencia de Negocios para la vigilancia y proyección del dengue en Ecuador**

![Python](https://img.shields.io/badge/Python-3-3776AB?logo=python&logoColor=white)
![PostgreSQL](https://img.shields.io/badge/PostgreSQL-16-4169E1?logo=postgresql&logoColor=white)
![Docker](https://img.shields.io/badge/Docker-compose-2496ED?logo=docker&logoColor=white)
![Estado](https://img.shields.io/badge/estado-en%20desarrollo-orange)

Grupo **Esqueletos** · Universidad Técnica Estatal de Quevedo

</div>

---

## <img src="docs/img/contexto.svg" width="22" height="22" align="top"> Contexto académico

| | |
|---|---|
| **Universidad** | Universidad Técnica Estatal de Quevedo (UTEQ) |
| **Facultad** | Ciencias de la Computación |
| **Carrera** | Ingeniería de Software, 7mo nivel, paralelo A |
| **Asignatura** | Inteligencia de Negocios |
| **Docente** | Ing. Iván F. Jaramillo |
| **Periodo** | SPA 2026-2027 |
| **Proyecto** | Proyecto de Fin de Curso (PFC): BI del dengue en Ecuador |

## <img src="docs/img/grupo.svg" width="22" height="22" align="top"> Grupo Esqueletos

| Integrante |
|---|
| Joseph Calderón |
| Humberto Herrera |
| Byron Loor |
| Eduardo Reinoso |
| John Silva |

## <img src="docs/img/descripcion.svg" width="22" height="22" align="top"> Descripción

Sistema que centraliza casos de dengue, clima e intervenciones preventivas por cantón y semana epidemiológica en una base PostgreSQL, alimentada con un proceso ETL (extracción, transformación y carga) en Python.

Los datos son **sintéticos** y cada tabla declara su origen en el informe. Los cantones tienen nombre y provincia reales; población y coordenadas son inventadas.

## <img src="docs/img/estructura.svg" width="22" height="22" align="top"> Estructura

```text
dengue-bi-ec/
├── bd/sql/                  Scripts SQL: crear base, esquema y prueba de integridad
├── datos/
│   ├── crudo/               CSV generados, con problemas de calidad a propósito
│   ├── json/                Mismos datos crudos en JSON
│   └── procesado/           CSV limpios, listos para cargar
├── etl/                     generar_datos.py · preprocesado.py · etl_carga.py
├── docs/
│   ├── pfc/                 Contexto y esquema relacional del proyecto
│   └── practica-ga/         Informe de la Guía 2
├── docker-compose.yml       PostgreSQL 16 con el esquema precargado
└── requirements.txt         Dependencias de Python
```

| Componente | Estado |
|---|---|
| Esquema relacional (`bd/sql/`) | Listo |
| Generación, preprocesado y ETL (`etl/`) | Listo |
| Datos (`datos/`) | Listo |
| Contexto del PFC (`docs/pfc/`) | Listo |
| ER conceptual y normalización (`docs/practica-ga/`) | Pendiente |

## <img src="docs/img/modelo.svg" width="22" height="22" align="top"> Modelo de datos

Esquema `dengue` en 3FN (tercera forma normal), con 7 tablas:

- **Maestras:** `canton`, `entidad_publica`, `clasificacion_caso`, `tipo_intervencion`.
- **Transaccionales:** `caso_dengue`, `registro_climatico`, `intervencion_preventiva`.

El detalle está en [`docs/pfc/Dengue_BI_Contexto_y_Esquema_v4.pdf`](docs/pfc/Dengue_BI_Contexto_y_Esquema_v4.pdf).

## <img src="docs/img/ejecutar.svg" width="22" height="22" align="top"> Cómo ejecutarlo

**Requisitos:** Python 3, Docker (o PostgreSQL 16 instalado) y DBeaver o `psql`.

Desde la raíz del repositorio:

```bash
pip install -r requirements.txt
python etl/generar_datos.py     # 1. datos sintéticos crudos (semilla 42) en datos/crudo y datos/json
python etl/preprocesado.py      # 2. limpieza: escribe datos/procesado y tablas/gráficos del informe
docker compose up -d            # 3. PostgreSQL 16 (puerto 5432), base dengue_db y esquema dengue
python etl/etl_carga.py         # 4. carga los 7 CSV y verifica con COUNT(*)
```

`etl_carga.py` pide la clave de PostgreSQL o la lee de la variable `PGPASSWORD`. Con el `docker-compose.yml` incluido, usuario y clave son `postgres`.

<details>
<summary>Alternativa sin Docker: crear la base con los scripts SQL</summary>

Ejecutar en este orden. En DBeaver, cada archivo como script completo (Alt+X) y con auto-commit activo.

1. `bd/sql/01_crear_base.sql`: conectado a la base `postgres`. Crea `dengue_db`.
2. `bd/sql/02_esquema.sql`: conectado a `dengue_db`. Crea el esquema `dengue`. Se puede repetir, pero borra los datos existentes.
3. `bd/sql/03_prueba_integridad.sql`: conectado a `dengue_db`. Ejecuta 25 pruebas de llaves foráneas y restricciones, muestra el resultado y borra sus datos de prueba.

</details>

## <img src="docs/img/preprocesado.svg" width="22" height="22" align="top"> Preprocesado de datos

| Dataset | Registros crudos | Registros procesados | Nulos iniciales | Nulos finales |
|---|---:|---:|---:|---:|
| `caso_dengue` | 525 | 500 | 57 | 30 |
| `registro_climatico` | 480 | 480 | 20 | 0 |
| `intervencion_preventiva` | 150 | 150 | 12 | 12 |

Los nulos que quedan (`sexo` y `fecha_fin`) se conservan a propósito: no se inventa el dato y el esquema los permite. Las técnicas aplicadas son eliminación de duplicados, unificación de fechas y de sexo, regla IQR para precipitaciones extremas e imputación por mediana. El detalle completo está en el [informe de la Guía 2](docs/practica-ga/).
