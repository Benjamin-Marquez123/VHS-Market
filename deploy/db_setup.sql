-- Ejecutar en bd-14 como superusuario postgres:  sudo -u postgres psql -f db_setup.sql
-- Reemplazar la contraseña por una generada (openssl rand -base64 24). No subirla al repositorio.
CREATE ROLE vhs_app_14 LOGIN PASSWORD 'CAMBIAR_POR_CLAVE_GENERADA'
    NOSUPERUSER NOCREATEDB NOCREATEROLE NOREPLICATION;

CREATE DATABASE ti3062_14 OWNER vhs_app_14 ENCODING 'UTF8';

-- Nadie más puede conectarse a esta base
REVOKE ALL ON DATABASE ti3062_14 FROM PUBLIC;
