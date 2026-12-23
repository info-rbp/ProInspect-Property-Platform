#!/usr/bin/env bash
# Isolated PostgreSQL restore rehearsal. Creates disposable databases in the
# existing local PostgreSQL service, restores the verified Keycloak and
# Documenso dumps, checks SQL connectivity and drops only those disposable
# databases. Never overwrites the live databases or restores global roles.
# shellcheck source=common.sh
source "$(dirname -- "${BASH_SOURCE[0]}")/common.sh"
require_init
need python3

folder="${1:-}"
if [[ -z "$folder" ]]; then
  folder="$(find "$ROOT/.local/backups" -maxdepth 1 -type d -name 'snapshot-*' -print 2>/dev/null | sort | tail -n 1)"
fi
[[ -n "$folder" && -d "$folder" ]] || { echo "No backup folder found; run bash scripts/backup.sh --local first." >&2; exit 1; }
python3 "$ROOT/scripts/backup-manifest.py" verify "$(cd "$folder" && pwd)"

suffix="$(python3 -c 'import secrets; print(secrets.token_hex(4))')"
declare -a created=()
cleanup() {
  local db
  for db in "${created[@]:-}"; do
    if [[ -n "$db" ]]; then
      compose exec -T postgres dropdb -U postgres --if-exists "$db" >/dev/null 2>&1 || true
    fi
  done
}
trap cleanup EXIT

for pair in "proinspect_keycloak:pi_restore_kc_${suffix}" "proinspect_documenso:pi_restore_doc_${suffix}"; do
  source_db="${pair%%:*}"
  target_db="${pair##*:}"
  dump="$folder/$source_db.dump"
  test -s "$dump" || { echo "Missing dump: $source_db.dump" >&2; exit 1; }
  created+=("$target_db")
  compose exec -T postgres createdb -U postgres "$target_db"
  compose exec -T postgres pg_restore -U postgres --exit-on-error --no-owner --dbname "$target_db" < "$dump"
  result="$(compose exec -T postgres psql -U postgres -d "$target_db" -Atqc 'SELECT 1')"
  test "$result" = 1
  echo "Restored $source_db into disposable database $target_db"
done
echo "Isolated PostgreSQL restore rehearsal passed for Keycloak and Documenso dumps. Live databases were not changed."
