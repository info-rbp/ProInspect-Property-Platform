#!/usr/bin/env bash
# shellcheck source=common.sh
source "$(dirname -- "${BASH_SOURCE[0]}")/common.sh"
require_init
# SC2016: single quotes are intentional; variables expand inside the container.
# shellcheck disable=SC2016
test "$(compose exec -T mariadb sh -ec 'export MYSQL_PWD="$MARIADB_ROOT_PASSWORD"; mariadb -uroot -Nse "SELECT 1"')" = 1
# shellcheck disable=SC2016
test "$(compose exec -T postgres sh -ec 'PGPASSWORD="$KEYCLOAK_DB_PASSWORD" psql -h 127.0.0.1 -U proinspect_keycloak -d proinspect_keycloak -Atqc "SELECT 1"')" = 1
# shellcheck disable=SC2016
test "$(compose exec -T postgres sh -ec 'PGPASSWORD="$DOCUMENSO_DB_PASSWORD" psql -h 127.0.0.1 -U proinspect_documenso -d proinspect_documenso -Atqc "SELECT 1"')" = 1
# shellcheck disable=SC2016
if compose exec -T postgres sh -ec 'PGPASSWORD="$KEYCLOAK_DB_PASSWORD" psql -h 127.0.0.1 -U proinspect_keycloak -d proinspect_documenso -Atqc "SELECT 1"' >/dev/null 2>&1; then echo "Unexpected cross-database access" >&2; exit 1; fi
# shellcheck disable=SC2016
if compose exec -T postgres sh -ec 'PGPASSWORD="$DOCUMENSO_DB_PASSWORD" psql -h 127.0.0.1 -U proinspect_documenso -d proinspect_keycloak -Atqc "SELECT 1"' >/dev/null 2>&1; then echo "Unexpected cross-database access" >&2; exit 1; fi
test "$(compose exec -T redis-cache redis-cli ping)" = PONG
test "$(compose exec -T redis-queue redis-cli ping)" = PONG
curl -fsS --max-time 10 http://127.0.0.1:8025/readyz >/dev/null
echo "Database, role separation, Redis and Mailpit checks passed."
