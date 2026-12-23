#!/usr/bin/env bash
set -euo pipefail
ROOT="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$ROOT"
umask 077
compose() { docker compose --project-name proinspect-runtime --env-file "$ROOT/.env" -f "$ROOT/compose.yaml" "$@"; }
tunnel_compose() { docker compose --project-name proinspect-runtime --env-file "$ROOT/.env" -f "$ROOT/compose.yaml" -f "$ROOT/compose.tunnel.yaml" "$@"; }
services_compose() { compose --profile identity --profile signing "$@"; }
all_compose() { docker compose --project-name proinspect-runtime --env-file "$ROOT/.env" -f "$ROOT/compose.yaml" -f "$ROOT/compose.tunnel.yaml" --profile identity --profile signing "$@"; }
need() { command -v "$1" >/dev/null 2>&1 || { printf 'Missing prerequisite: %s\n' "$1" >&2; exit 1; }; }
require_init() { test -f "$ROOT/.env" || { echo "Run bash scripts/init.sh first." >&2; exit 1; }; }
