#!/usr/bin/env bash
source "$(dirname -- "${BASH_SOURCE[0]}")/common.sh"
need restic
set -a
source "$ROOT/.local/backup.env"
set +a
: "${RESTIC_REPOSITORY:?Set repository}" "${RESTIC_PASSWORD_FILE:?Set password file}"
restic check
target="$(mktemp -d "$ROOT/.local/restore/verify-XXXXXX")"
restic restore latest --tag proinspect-development --target "$target" --verify
echo "Encrypted backup integrity and file retrieval checked in $target. No database was overwritten. Test SQL import and native application recovery separately in disposable containers."
