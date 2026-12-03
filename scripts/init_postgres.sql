-- Least-privilege PostgreSQL setup for CS-Department-ERP (Production)
-- Run as PostgreSQL superuser before running `manage.py migrate`.

CREATE DATABASE cs_department_erp;
\c cs_department_erp

CREATE SCHEMA IF NOT EXISTS cs_erp;
REVOKE ALL ON SCHEMA public FROM PUBLIC;

-- Dedicated least-privilege application role (no SUPERUSER, no CREATEDB, no CREATEROLE)
CREATE USER cs_erp_app WITH PASSWORD 'CHANGE_ME_STRONG_PASSWORD';
ALTER ROLE cs_erp_app SET search_path TO cs_erp;

GRANT USAGE ON SCHEMA cs_erp TO cs_erp_app;
GRANT SELECT, INSERT, UPDATE, DELETE ON ALL TABLES IN SCHEMA cs_erp TO cs_erp_app;
GRANT USAGE, SELECT ON ALL SEQUENCES IN SCHEMA cs_erp TO cs_erp_app;

ALTER DEFAULT PRIVILEGES IN SCHEMA cs_erp
    GRANT SELECT, INSERT, UPDATE, DELETE ON TABLES TO cs_erp_app;
ALTER DEFAULT PRIVILEGES IN SCHEMA cs_erp
    GRANT USAGE, SELECT ON SEQUENCES TO cs_erp_app;
