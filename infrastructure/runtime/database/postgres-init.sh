#!/bin/sh
set -eu
# The official PostgreSQL image runs this only on an empty data volume.
psql -v ON_ERROR_STOP=1 --username "$POSTGRES_USER" --dbname postgres <<'SQL'
\getenv kc_password KEYCLOAK_DB_PASSWORD
\getenv doc_password DOCUMENSO_DB_PASSWORD
CREATE ROLE proinspect_keycloak LOGIN PASSWORD :'kc_password' NOSUPERUSER NOCREATEDB NOCREATEROLE;
CREATE ROLE proinspect_documenso LOGIN PASSWORD :'doc_password' NOSUPERUSER NOCREATEDB NOCREATEROLE;
CREATE DATABASE proinspect_keycloak OWNER proinspect_keycloak;
CREATE DATABASE proinspect_documenso OWNER proinspect_documenso;
REVOKE CONNECT ON DATABASE proinspect_keycloak FROM PUBLIC;
REVOKE CONNECT ON DATABASE proinspect_documenso FROM PUBLIC;
GRANT CONNECT ON DATABASE proinspect_keycloak TO proinspect_keycloak;
GRANT CONNECT ON DATABASE proinspect_documenso TO proinspect_documenso;
SQL
