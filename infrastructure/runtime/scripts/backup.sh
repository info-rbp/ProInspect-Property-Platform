#!/usr/bin/env bash
# shellcheck source=common.sh
source "$(dirname -- "${BASH_SOURCE[0]}")/common.sh"
require_init
mode="${1:---local}"
[[ "$mode" = --local || "$mode" = --remote ]] || { echo "Use --local or --remote" >&2; exit 1; }
mkdir "$ROOT/.local/backup.lock" 2>/dev/null || { echo "Backup already running or stale lock; investigate." >&2; exit 1; }
trap 'rmdir "$ROOT/.local/backup.lock"' EXIT
work="$(mktemp -d "$ROOT/.local/backups/snapshot-$(date -u +%Y%m%dT%H%M%SZ)-XXXXXX")"
chmod 700 "$work"
# single quotes are intentional: the inner script expands inside the container.
# shellcheck disable=SC2016
compose exec -T mariadb sh -ec 'export MYSQL_PWD="$MARIADB_ROOT_PASSWORD"; mariadb-dump -uroot --all-databases --single-transaction --routines --events --triggers --hex-blob' | gzip -c > "$work/mariadb.sql.gz"
compose exec -T postgres pg_dumpall -U postgres --globals-only > "$work/postgres-globals.sql"
for db in proinspect_keycloak proinspect_documenso; do
  compose exec -T postgres pg_dump -U postgres -Fc "$db" > "$work/$db.dump"
  test -s "$work/$db.dump" || { echo "Empty PostgreSQL dump: $db" >&2; exit 1; }
  compose exec -T postgres pg_restore --list < "$work/$db.dump" >/dev/null
done
gzip -t "$work/mariadb.sql.gz"
test -s "$work/postgres-globals.sql" || { echo "Empty PostgreSQL globals dump" >&2; exit 1; }
# Redis cache is disposable. Active queue and application-consistent backups must be addressed when Frappe is installed.
git rev-parse HEAD > "$work/git-commit.txt"
if [[ -n "$(services_compose ps -q keycloak 2>/dev/null || true)" ]]; then
  # Realm export excludes users; credentials remain in the private PostgreSQL dump
  # and are never written to an unencrypted manifest-only artifact by default.
  services_compose exec -T keycloak /opt/keycloak/bin/kc.sh export --realm proinspect --users skip --file /tmp/proinspect-realm-export.json >/dev/null
  services_compose exec -T keycloak cat /tmp/proinspect-realm-export.json > "$work/keycloak-realm-export.json"
  services_compose exec -T keycloak rm -f /tmp/proinspect-realm-export.json >/dev/null
fi
python3 "$ROOT/scripts/backup-manifest.py" write "$work" "$(git rev-parse HEAD)"
python3 "$ROOT/scripts/backup-manifest.py" verify "$work"
if [[ "$mode" = --remote ]]; then
  need restic
  need python3
  # This file is locally generated, owner-only, and must be trusted by the operator.
  set -a
  # shellcheck disable=SC1091
  source "$ROOT/.local/backup.env"
  set +a
  : "${RESTIC_REPOSITORY:?Set private R2 repository}" "${RESTIC_PASSWORD_FILE:?Set restic password file}" "${AWS_ACCESS_KEY_ID:?Set bucket access key}" "${AWS_SECRET_ACCESS_KEY:?Set bucket secret}"
  test -r "$RESTIC_PASSWORD_FILE"
  # Require D1 export and document copy for a full platform backup, not just local database dumps.
  : "${CLOUDFLARE_ACCOUNT_ID:?Set account ID}" "${PROINSPECT_D1_DATABASE_ID:?Set dedicated D1 ID}" "${CLOUDFLARE_D1_EXPORT_TOKEN:?Set D1 export token}" "${R2_DOCUMENTS_SOURCE:?Set read-only document remote}"
  need rclone
  python3 "$ROOT/backups/export-d1.py" "$work/d1.sql"
  test -s "$work/d1.sql" || { echo "Empty D1 export" >&2; exit 1; }
  mkdir -m 700 "$work/documents"
  rclone copy "$R2_DOCUMENTS_SOURCE" "$work/documents" --quiet
  paths="$ROOT/.local/app-backup-paths.txt"
  # Native app backup exports should be added here after installation; never copy a live database volume.
  restic backup --tag proinspect-development "$work" --files-from "$paths"
  restic snapshots --tag proinspect-development --latest 1
else
  echo "Local database dumps, optional realm export and checksum manifest only; independent D1/document backup requires --remote."
fi
printf 'Backup files written to %s\n' "$work"
