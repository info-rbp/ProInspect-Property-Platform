#!/usr/bin/env bash
# Non-destructive encrypted backup retrieval check. Use --local <dir> to verify
# a local snapshot manifest/checksums without requiring restic credentials.
# shellcheck source=common.sh
source "$(dirname -- "${BASH_SOURCE[0]}")/common.sh"
if [[ "${1:-}" == --local ]]; then
  folder="${2:-}"
  [[ -n "$folder" && -d "$folder" ]] || { echo "Usage: bash scripts/restore-check.sh --local <backup-folder>" >&2; exit 2; }
  python3 "$ROOT/scripts/backup-manifest.py" verify "$(cd "$folder" && pwd)"
  echo "Local manifest verification passed. SQL import rehearsal requires scripts/restore-drill.sh against a disposable database."
  exit 0
fi
need restic
# shellcheck disable=SC1091
source "$ROOT/.local/backup.env"
set +a
: "${RESTIC_REPOSITORY:?Set repository}" "${RESTIC_PASSWORD_FILE:?Set password file}"
restic check
target="$(mktemp -d "$ROOT/.local/restore/verify-XXXXXX")"
restic restore latest --tag proinspect-development --target "$target" --verify
manifest="$(find "$target" -name manifest.json -type f -print -quit)"
if [[ -n "$manifest" ]]; then
  python3 "$ROOT/scripts/backup-manifest.py" verify "$(dirname "$manifest")"
fi
echo "Encrypted backup integrity, file retrieval and manifest verification checked in $target. No database was overwritten. Test SQL import and native application recovery separately in disposable containers."
