#!/usr/bin/env bash
# shellcheck source=common.sh
source "$(dirname -- "${BASH_SOURCE[0]}")/common.sh"
kind="${1:-}"
case "$kind" in
  monitor) args=( "$ROOT/scripts/monitor.sh" ); if [[ "${2:-}" = --tunnel ]]; then args+=(--tunnel); fi ;;
  backup) args=( "$ROOT/scripts/backup.sh" "${2:---local}" ) ;;
  *) echo "Usage: scheduled.sh monitor [--tunnel] | backup [--local|--remote]" >&2; exit 1 ;;
esac
log="$ROOT/.local/logs/$kind-$(date -u +%Y%m%d).log"
mkdir -p "$(dirname "$log")"
if bash "${args[@]}" >> "$log" 2>&1; then
  printf '%s OK\n' "$(date -u +%FT%TZ)" >> "$log"
else
  printf '%s FAILED\n' "$(date -u +%FT%TZ)" >> "$log"
  if command -v logger >/dev/null 2>&1; then logger -t proinspect-runtime "$kind failed; inspect private local log"; fi
  echo "ProInspect $kind failed; inspect $log" >&2
  exit 1
fi
