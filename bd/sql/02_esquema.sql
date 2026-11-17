-- 02_esquema.sql
-- Esquema "dengue" con 7 tablas: 4 maestras y 3 transaccionales (3FN).
-- Ejecutar conectado a dengue_db, como script completo (DBeaver: Alt+X).
-- Es re-ejecutable: borra y recrea el esquema, por lo que elimina los datos que tuviera.

DROP SCHEMA IF EXISTS dengue CASCADE;
CREATE SCHEMA dengue;

-- ---------------------------------------------------------------
-- TABLAS MAESTRAS (sin llaves foráneas)
-- ---------------------------------------------------------------

CREATE TABLE dengue.canton (
    id_canton   INTEGER       NOT NULL,
    nombre      VARCHAR(80)   NOT NULL,
    provincia   VARCHAR(60)   NOT NULL,
    poblacion   INTEGER       NOT NULL,
    latitud     NUMERIC(9,6),
    longitud    NUMERIC(9,6),
    CONSTRAINT pk_canton           PRIMARY KEY (id_canton),
    CONSTRAINT uq_canton_nombre    UNIQUE (nombre, provincia),
    CONSTRAINT ck_canton_poblacion CHECK (poblacion > 0),
    CONSTRAINT ck_canton_latitud   CHECK (latitud  BETWEEN -90  AND 90),
    CONSTRAINT ck_canton_longitud  CHECK (longitud BETWEEN -180 AND 180)
);

CREATE TABLE dengue.entidad_publica (
    id_entidad  INTEGER       NOT NULL,
    nombre      VARCHAR(100)  NOT NULL,
    nivel       VARCHAR(20)   NOT NULL,
    CONSTRAINT pk_entidad_publica PRIMARY KEY (id_entidad),
    CONSTRAINT uq_entidad_nombre  UNIQUE (nombre),
    CONSTRAINT ck_entidad_nivel   CHECK (nivel IN ('nacional', 'distrital', 'municipal'))
);

CREATE TABLE dengue.clasificacion_caso (
    id_clasificacion INTEGER     NOT NULL,
    nombre           VARCHAR(40) NOT NULL,
    CONSTRAINT pk_clasificacion_caso PRIMARY KEY (id_clasificacion),
    CONSTRAINT uq_clasificacion_nombre UNIQUE (nombre)
);

CREATE TABLE dengue.tipo_intervencion (
    id_tipo  INTEGER      NOT NULL,
    nombre   VARCHAR(60)  NOT NULL,
    CONSTRAINT pk_tipo_intervencion PRIMARY KEY (id_tipo),
    CONSTRAINT uq_tipo_nombre       UNIQUE (nombre)
);

-- ---------------------------------------------------------------
-- TABLAS TRANSACCIONALES (con llaves foráneas)
-- ---------------------------------------------------------------

CREATE TABLE dengue.caso_dengue (
    id_caso            BIGINT    NOT NULL,
    id_canton          INTEGER   NOT NULL,
    id_clasificacion   INTEGER   NOT NULL,
    fecha_notificacion DATE      NOT NULL,
    anio               SMALLINT  NOT NULL,
    semana_epi         SMALLINT  NOT NULL,
    sexo               CHAR(1),
    edad               SMALLINT,
    hospitalizado      BOOLEAN   NOT NULL,
    fallecido          BOOLEAN   NOT NULL,
    CONSTRAINT pk_caso_dengue   PRIMARY KEY (id_caso),
    CONSTRAINT fk_caso_canton   FOREIGN KEY (id_canton)
        REFERENCES dengue.canton (id_canton) ON DELETE RESTRICT,
    CONSTRAINT fk_caso_clasif   FOREIGN KEY (id_clasificacion)
        REFERENCES dengue.clasificacion_caso (id_clasificacion) ON DELETE RESTRICT,
    CONSTRAINT ck_caso_semana   CHECK (semana_epi BETWEEN 1 AND 53),
    CONSTRAINT ck_caso_sexo     CHECK (sexo IN ('M', 'F')),
    CONSTRAINT ck_caso_edad     CHECK (edad BETWEEN 0 AND 120)
);

CREATE TABLE dengue.registro_climatico (
    id_canton         INTEGER       NOT NULL,
    anio              SMALLINT      NOT NULL,
    semana_epi        SMALLINT      NOT NULL,
    temp_promedio     NUMERIC(4,1),
    precipitacion_mm  NUMERIC(6,1),
    CONSTRAINT pk_registro_climatico PRIMARY KEY (id_canton, anio, semana_epi),
    CONSTRAINT fk_clima_canton       FOREIGN KEY (id_canton)
        REFERENCES dengue.canton (id_canton) ON DELETE RESTRICT,
    CONSTRAINT ck_clima_semana       CHECK (semana_epi BETWEEN 1 AND 53),
    CONSTRAINT ck_clima_precip       CHECK (precipitacion_mm >= 0)
);

CREATE TABLE dengue.intervencion_preventiva (
    id_intervencion  INTEGER   NOT NULL,
    id_canton        INTEGER   NOT NULL,
    id_entidad       INTEGER   NOT NULL,
    id_tipo          INTEGER   NOT NULL,
    fecha_inicio     DATE      NOT NULL,
    fecha_fin        DATE,     -- NULL = plan en curso
    CONSTRAINT pk_intervencion         PRIMARY KEY (id_intervencion),
    CONSTRAINT fk_interv_canton        FOREIGN KEY (id_canton)
        REFERENCES dengue.canton (id_canton) ON DELETE RESTRICT,
    CONSTRAINT fk_interv_entidad       FOREIGN KEY (id_entidad)
        REFERENCES dengue.entidad_publica (id_entidad) ON DELETE RESTRICT,
    CONSTRAINT fk_interv_tipo          FOREIGN KEY (id_tipo)
        REFERENCES dengue.tipo_intervencion (id_tipo) ON DELETE RESTRICT,
    CONSTRAINT ck_interv_fechas        CHECK (fecha_fin IS NULL OR fecha_fin >= fecha_inicio)
);

-- ---------------------------------------------------------------
-- ÍNDICES sobre las llaves foráneas (PostgreSQL no los crea solo)
-- Aceleran los cruces por cantón y por semana del tablero.
-- ---------------------------------------------------------------
CREATE INDEX ix_caso_canton   ON dengue.caso_dengue (id_canton);
CREATE INDEX ix_caso_semana   ON dengue.caso_dengue (anio, semana_epi);
CREATE INDEX ix_interv_canton ON dengue.intervencion_preventiva (id_canton);
