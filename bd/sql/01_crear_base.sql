-- 01_crear_base.sql
-- Crea la base de datos del proyecto de dengue.
-- Ejecutar conectado a la base "postgres" (NO a dengue_db) y con auto-commit activo,
-- porque CREATE DATABASE no puede correr dentro de una transacción.

CREATE DATABASE dengue_db;
