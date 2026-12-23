#!/usr/bin/env bash
# Non-destructive host capacity audit. Run before pulling application images,
# building images or accepting an integrated deployment. Reports only; pass
# --require to fail when the configured minimums are not met.
# shellcheck source=common.sh
source "$(dirname -- "${BASH_SOURCE[0]}")/common.sh"
need docker
need awk

require=0
while [[ $# -gt 0 ]]; do
  case "$1" in
    --require) require=1 ;;
    *) echo "Usage: bash scripts/capacity.sh [--require]" >&2; exit 2 ;;
  esac
  shift
done

min_disk_gib="${PROINSPECT_MIN_FREE_DISK_GIB:-12}"
min_mem_gib="${PROINSPECT_MIN_DOCKER_MEM_GIB:-6}"
[[ "$min_disk_gib" =~ ^[0-9]+$ ]] || { echo "Invalid PROINSPECT_MIN_FREE_DISK_GIB" >&2; exit 2; }
[[ "$min_mem_gib" =~ ^[0-9]+$ ]] || { echo "Invalid PROINSPECT_MIN_DOCKER_MEM_GIB" >&2; exit 2; }

docker info >/dev/null
docker_os="$(docker info --format '{{.OSType}}')"
cpus="$(docker info --format '{{.NCPU}}')"
mem_bytes="$(docker info --format '{{.MemTotal}}')"
free_kb="$(df -Pk "$ROOT" | awk 'NR==2 {print $4}')"
usage_pct="$(df -Pk "$ROOT" | awk 'NR==2 {gsub(/%/,"",$5); print $5}')"
[[ "$mem_bytes" =~ ^[0-9]+$ && "$free_kb" =~ ^[0-9]+$ ]] || { echo "Unable to determine host capacity." >&2; exit 1; }

mem_mib=$((mem_bytes / 1024 / 1024))
free_mib=$((free_kb / 1024))
min_disk_mib=$((min_disk_gib * 1024))
min_mem_mib=$((min_mem_gib * 1024))

printf 'Docker: %s, CPUs=%s, memory=%s MiB\n' "$docker_os" "$cpus" "$mem_mib"
printf 'Host free disk near checkout: %s MiB (usage %s%%)\n' "$free_mib" "$usage_pct"
printf 'Recommended minimums: free disk %s MiB, Docker memory %s MiB\n' "$min_disk_mib" "$min_mem_mib"

status=0
if [[ "$docker_os" != linux ]]; then
  echo "Insufficient: Docker must be running Linux containers." >&2
  status=1
fi
if (( free_mib < min_disk_mib )); then
  echo "Insufficient: free host disk is below ${min_disk_gib} GiB; do not pull or build application images yet." >&2
  status=1
fi
if (( mem_mib < min_mem_mib )); then
  echo "Insufficient: Docker memory is below ${min_mem_gib} GiB; full integrated stack acceptance is unsafe." >&2
  status=1
fi

if (( status != 0 )); then
  if (( require == 1 )); then exit 1; fi
  echo "Capacity warning only. Free space or allocate more Docker memory before integrated stack work."
else
  echo "Capacity check passed for the configured minimums."
fi

if command -v docker >/dev/null 2>&1; then
  docker system df 2>/dev/null || true
fi
