#!/usr/bin/env bash
# shellcheck source=common.sh
source "$(dirname -- "${BASH_SOURCE[0]}")/common.sh"
need git
need python3
need docker
need curl
docker version --format '{{.Server.Version}}'
docker compose version
docker info --format 'Docker engine: {{.OSType}} / {{.Architecture}}; CPUs={{.NCPU}}; memory bytes={{.MemTotal}}'
python3 "$ROOT/scripts/validate-pins.py"
test "$(docker info --format '{{.OSType}}')" = linux || { echo "Switch Docker to Linux containers." >&2; exit 1; }
df -h "$ROOT"
if test -f .env; then
  compose config --quiet
fi
bash "$ROOT/scripts/capacity.sh" || true
echo "Use Linux/WSL2 or macOS with Docker Linux VM. Allocate sufficient RAM and disk; keep the computer awake for remote access."
