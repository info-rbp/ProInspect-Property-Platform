# Capacity and preflight

Status: gate implemented and measured read-only on 2026-12-23. Current host **fails** the configured minimums, so combined runtime startup, image pulls/builds and live backup/rehearsal must not be attempted until capacity is resolved through approved host administration.

## Gate definition

`infrastructure/runtime/scripts/capacity.sh [--require]` is non-destructive and reports:

- Docker engine OS/architecture, CPU count and memory (`docker info`),
- host filesystem free/used space near the checkout (`df -Pk`),
- `docker system df` summary when Docker is available (informational only).

Configured defaults (overridable for an approved host via `PROINSPECT_MIN_FREE_DISK_GIB` and `PROINSPECT_MIN_DOCKER_MEM_GIB`):

| Gate | Minimum | Measured 2026-12-23 | Result |
| --- | --- | --- | --- |
| Docker OSType | `linux` | `linux` | Pass |
| Docker memory | 6 GiB | 4,107,075,584 bytes ≈ 3.83 GiB | **Fail** |
| Host disk free near `infrastructure/runtime` | 12 GiB | ≈ 5.4–5.7 GiB free at 98% used across read-only probes (see generated acceptance report for its final read) | **Fail** |
| Host architecture | Tested target `linux/arm64` for candidate | Docker `aarch64`, 4 CPUs | Noted; verify accepted image architecture separately |

Without `--require`, `capacity.sh` reports findings and exits zero for diagnostic visibility; `preflight.sh` reports a warning. With `--require`, it exits non-zero when Docker is unavailable or either minimum fails.

The [runtime README](../../infrastructure/runtime/README.md) recommends roughly 16 GB RAM and sufficient disk for the eventual combined stack. Compose `mem_limit` declarations total approximately 7.4 GiB across base/identity/signing services (MariaDB 2 GB, PostgreSQL 2 GB, Redis cache 384 MB, Redis queue 768 MB, Mailpit 256 MB, Keycloak 1 GB, Documenso 1 GB) before container overhead, Frappe backend/frontend/workers/Flow runtime and image layers. The current 3.83 GiB Docker allocation is insufficient.

## Preservation constraints

- Preserve the historical 11 GB Frappe image layers and `proinspect/frappe:16-verified-baseline` tag.
- Do **not** run `docker system prune`, `docker volume prune`, `docker image prune -a`, or `docker compose down -v` to create space or recover capacity.
- Preserve existing containers `proinspect-frappe`/`proinspect-runtime`, network `proinspect-runtime-frappe`, volume `proinspect-frappe_sites` and site `test-frappe.proinspect.systems`.
- Close only by approved disk cleanup outside Docker/orphaned data, or by increasing Docker Desktop memory/disk allocation and re-running the gate. Record the new measurement.

## Why this blocks closeout

The existing project instruction was to leave the operational local Frappe stack untouched during Phase 1 closeout and not pull/build/run the combined stack. The gate failure independently blocks:

- combined base + `identity` + `signing` profile runtime tests (Keycloak, Documenso),
- pulling the full pinned image set and recording resolution evidence,
- candidate image pull/test on this host (acceptance must instead run on the disposable hosted ARM64 runner),
- live local backup and isolated restore drill against the existing database services (requires an authorized operator window plus safe space).

`validate-compose.py` still verifies all four Compose profile combinations with a synthetic temporary environment (never reading private `.env`), so configuration correctness is statically checked without starting containers.

## Operator commands

```bash
bash -c '
  cd infrastructure/runtime
  bash scripts/capacity.sh
  bash scripts/capacity.sh --require
'
```

Do not continue to [DEPLOYMENT_SEQUENCE.md](DEPLOYMENT_SEQUENCE.md) steps that pull/start services if `--require` fails; record the measurement in the [acceptance evidence register](../registers/ACCEPTANCE_EVIDENCE_REGISTER.md) when it is later resolved.
