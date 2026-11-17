-- 03_prueba_integridad.sql
-- Prueba de integridad referencial y de restricciones sobre el esquema "dengue".
-- Ejecutar conectado a dengue_db, como script completo (DBeaver: Alt+X), después de 02_esquema.sql.
-- Cada prueba intenta una operación y registra si la base la ACEPTÓ o la RECHAZÓ
-- y qué restricción actuó. Al final muestra la tabla de resultados (evidencia para el informe).
-- Los datos de prueba usan ids >= 900001 y se borran al final; no tocan los datos del ETL.

CREATE TEMP TABLE resultado_prueba (
    n            SERIAL,
    prueba       TEXT,
    resultado    TEXT,
    restriccion  TEXT,
    esperado     TEXT,
    cumple       TEXT
);

CREATE FUNCTION pg_temp.probar(p_prueba TEXT, p_sql TEXT, p_esperado TEXT)
RETURNS VOID LANGUAGE plpgsql AS $$
DECLARE
    v_resultado TEXT;
    v_constraint TEXT := '-';
    v_columna TEXT;
BEGIN
    BEGIN
        EXECUTE p_sql;
        v_resultado := 'ACEPTADO';
    EXCEPTION WHEN OTHERS THEN
        GET STACKED DIAGNOSTICS v_constraint = CONSTRAINT_NAME, v_columna = COLUMN_NAME;
        v_resultado := 'RECHAZADO';
        IF v_constraint IS NULL OR v_constraint = '' THEN
            v_constraint := 'NOT NULL (' || COALESCE(v_columna, '?') || ')';
        END IF;
    END;
    INSERT INTO pg_temp.resultado_prueba (prueba, resultado, restriccion, esperado, cumple)
    VALUES (p_prueba, v_resultado, v_constraint, p_esperado,
            CASE WHEN v_resultado = p_esperado THEN 'SI' ELSE 'NO' END);
END $$;

-- A. Inserciones válidas (deben ser aceptadas)
SELECT pg_temp.probar('Insertar cantón válido',
  $q$INSERT INTO dengue.canton VALUES (900001,'Cantón de prueba','Provincia de prueba',50000,-1.0,-79.5)$q$, 'ACEPTADO');
SELECT pg_temp.probar('Insertar entidad pública válida',
  $q$INSERT INTO dengue.entidad_publica VALUES (900001,'Entidad de prueba','municipal')$q$, 'ACEPTADO');
SELECT pg_temp.probar('Insertar clasificación válida',
  $q$INSERT INTO dengue.clasificacion_caso VALUES (900001,'Clasificación de prueba')$q$, 'ACEPTADO');
SELECT pg_temp.probar('Insertar tipo de intervención válido',
  $q$INSERT INTO dengue.tipo_intervencion VALUES (900001,'Tipo de prueba')$q$, 'ACEPTADO');
SELECT pg_temp.probar('Insertar caso válido',
  $q$INSERT INTO dengue.caso_dengue VALUES (900001,900001,900001,'2026-03-10',2026,11,'F',30,false,false)$q$, 'ACEPTADO');
SELECT pg_temp.probar('Insertar registro climático válido',
  $q$INSERT INTO dengue.registro_climatico VALUES (900001,2026,11,26.5,40.0)$q$, 'ACEPTADO');
SELECT pg_temp.probar('Insertar intervención válida',
  $q$INSERT INTO dengue.intervencion_preventiva VALUES (900001,900001,900001,900001,'2026-03-01',NULL)$q$, 'ACEPTADO');

-- B. Llaves foráneas (deben ser rechazadas)
SELECT pg_temp.probar('Caso con cantón inexistente',
  $q$INSERT INTO dengue.caso_dengue VALUES (900002,999999,900001,'2026-03-10',2026,11,'M',20,false,false)$q$, 'RECHAZADO');
SELECT pg_temp.probar('Caso con clasificación inexistente',
  $q$INSERT INTO dengue.caso_dengue VALUES (900003,900001,999999,'2026-03-10',2026,11,'M',20,false,false)$q$, 'RECHAZADO');
SELECT pg_temp.probar('Registro climático con cantón inexistente',
  $q$INSERT INTO dengue.registro_climatico VALUES (999999,2026,12,26.0,10.0)$q$, 'RECHAZADO');
SELECT pg_temp.probar('Intervención con entidad inexistente',
  $q$INSERT INTO dengue.intervencion_preventiva VALUES (900002,900001,999999,900001,'2026-03-01',NULL)$q$, 'RECHAZADO');
SELECT pg_temp.probar('Intervención con tipo inexistente',
  $q$INSERT INTO dengue.intervencion_preventiva VALUES (900003,900001,900001,999999,'2026-03-01',NULL)$q$, 'RECHAZADO');
SELECT pg_temp.probar('Borrar cantón que tiene casos asociados',
  $q$DELETE FROM dengue.canton WHERE id_canton = 900001$q$, 'RECHAZADO');

-- C. Llaves primarias y únicas (deben ser rechazadas)
SELECT pg_temp.probar('Registro climático repetido (mismo cantón, año y semana)',
  $q$INSERT INTO dengue.registro_climatico VALUES (900001,2026,11,27.0,5.0)$q$, 'RECHAZADO');
SELECT pg_temp.probar('Caso con id repetido',
  $q$INSERT INTO dengue.caso_dengue VALUES (900001,900001,900001,'2026-03-11',2026,11,'M',20,false,false)$q$, 'RECHAZADO');
SELECT pg_temp.probar('Cantón repetido (mismo nombre y provincia)',
  $q$INSERT INTO dengue.canton VALUES (900002,'Cantón de prueba','Provincia de prueba',1000,-1.0,-79.5)$q$, 'RECHAZADO');
SELECT pg_temp.probar('Clasificación con nombre repetido',
  $q$INSERT INTO dengue.clasificacion_caso VALUES (900002,'Clasificación de prueba')$q$, 'RECHAZADO');

-- D. Restricciones de dominio y nulos (deben ser rechazadas)
SELECT pg_temp.probar('Cantón con población 0',
  $q$INSERT INTO dengue.canton VALUES (900003,'Otro cantón','Provincia de prueba',0,-1.0,-79.5)$q$, 'RECHAZADO');
SELECT pg_temp.probar('Caso con semana epidemiológica 54',
  $q$INSERT INTO dengue.caso_dengue VALUES (900004,900001,900001,'2026-03-10',2026,54,'M',20,false,false)$q$, 'RECHAZADO');
SELECT pg_temp.probar('Caso con edad 130',
  $q$INSERT INTO dengue.caso_dengue VALUES (900005,900001,900001,'2026-03-10',2026,11,'M',130,false,false)$q$, 'RECHAZADO');
SELECT pg_temp.probar('Caso con sexo distinto de M o F',
  $q$INSERT INTO dengue.caso_dengue VALUES (900006,900001,900001,'2026-03-10',2026,11,'X',20,false,false)$q$, 'RECHAZADO');
SELECT pg_temp.probar('Caso sin fecha de notificación',
  $q$INSERT INTO dengue.caso_dengue VALUES (900007,900001,900001,NULL,2026,11,'M',20,false,false)$q$, 'RECHAZADO');
SELECT pg_temp.probar('Precipitación negativa',
  $q$INSERT INTO dengue.registro_climatico VALUES (900001,2026,13,26.0,-5.0)$q$, 'RECHAZADO');
SELECT pg_temp.probar('Intervención que termina antes de empezar',
  $q$INSERT INTO dengue.intervencion_preventiva VALUES (900004,900001,900001,900001,'2026-03-10','2026-03-01')$q$, 'RECHAZADO');
SELECT pg_temp.probar('Entidad con nivel no permitido',
  $q$INSERT INTO dengue.entidad_publica VALUES (900002,'Otra entidad','regional')$q$, 'RECHAZADO');

-- E. Limpieza de los datos de prueba (hijos primero)
DELETE FROM dengue.intervencion_preventiva WHERE id_intervencion >= 900001;
DELETE FROM dengue.registro_climatico      WHERE id_canton        >= 900001;
DELETE FROM dengue.caso_dengue             WHERE id_caso          >= 900001;
DELETE FROM dengue.canton                  WHERE id_canton        >= 900001;
DELETE FROM dengue.entidad_publica         WHERE id_entidad       >= 900001;
DELETE FROM dengue.clasificacion_caso      WHERE id_clasificacion >= 900001;
DELETE FROM dengue.tipo_intervencion       WHERE id_tipo          >= 900001;

-- Resultado: una fila por prueba; "cumple" debe ser SI en todas.
SELECT n, prueba, resultado, restriccion, esperado, cumple
FROM resultado_prueba
ORDER BY n;
