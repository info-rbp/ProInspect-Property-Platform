#!/usr/bin/env bash
# shellcheck source=common.sh
source "$(dirname -- "${BASH_SOURCE[0]}")/common.sh"
require_init
status=0
for svc in mariadb postgres redis-cache redis-queue mailpit; do
  id="$(compose ps -q "$svc")"
  if [[ -z "$id" ]]; then echo "$svc: missing"; status=1; continue; fi
  health="$(docker inspect --format '{{if .State.Health}}{{.State.Health.Status}}{{else}}{{.State.Status}}{{end}}' "$id")"
  printf '%s: %s\n' "$svc" "$health"
  if [[ "$health" != healthy && "$health" != running ]]; then status=1; fi
done
usage="$(df -Pk "$ROOT" | awk 'NR==2 {gsub(/%/,"",$5); print $5}')"
printf 'Host filesystem usage: %s%%\n' "$usage"
if [[ "$usage" =~ ^[0-9]+$ ]] && (( usage >= 85 )); then echo "Warning: filesystem usage >=85%"; status=1; fi
ids=()
while IFS= read -r id; do
  if [[ -n "$id" ]]; then ids+=("$id"); fi
done < <(compose ps -q)
if (( ${#ids[@]} > 0 )); then
  docker stats --no-stream --format '{{.Name}} CPU={{.CPUPerc}} MEM={{.MemUsage}}' "${ids[@]}"
fi
if [[ "${1:-}" = --tunnel ]]; then
  if curl -fsS --max-time 5 http://127.0.0.1:20241/ready >/dev/null; then echo "Tunnel: ready"; else echo "Tunnel: unavailable"; status=1; fi
fi
exit "$status"
