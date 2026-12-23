# Operations, monitoring and capacity

Status: scripts and runbooks are implemented and locally syntax/static tested; no existing service was started, restarted, backed up or monitored live during the 2026-12-23 closeout. Host capacity was measured read-only and is below configured combined-stack minimums.

## Runtime topology and ownership

| Component | Compose project / service | Network | Persistent storage | Ports |
| --- | --- | --- | --- | --- |
| MariaDB | `proinspect-runtime` / `mariadb` | `proinspect-runtime-frappe` | `mariadb-data` | none published |
| PostgreSQL 17 pin | `proinspect-runtime` / `postgres` | `proinspect-runtime-identity`, `proinspect-runtime-signing` | `postgres-data` | none published |
| Redis cache | `proinspect-runtime` / `redis-cache` | `proinspect-runtime-frappe` | ephemeral | none published |
| Redis queue | `proinspect-runtime` / `redis-queue` | `proinspect-runtime-frappe` | `redis-queue-data` | none published |
| Mailpit | `proinspect-runtime` / `mailpit` | frappe, identity, signing | `mailpit-data` | `127.0.0.1:8025` only |
| Keycloak (profile `identity`) | `proinspect-runtime` / `keycloak` | identity, frappe | PostgreSQL `proinspect_keycloak`; read-only realm import | none published |
| Documenso (profile `signing`) | `proinspect-runtime` / `documenso` | signing, frappe | PostgreSQL `proinspect_documenso`; read-only `.local/documenso-keys` mount | none published |
| Cloudflare tunnel (overlay) | `proinspect-runtime` / `cloudflared` | frappe, identity, signing | none | loopback metrics `127.0.0.1:20241` |
| Frappe application | `proinspect-frappe` | `proinspect-runtime-frappe` | external `proinspect-frappe_sites`; `flow-runtime` socket volume | frontend `127.0.0.1:8081` → `8080` |

Exact image references are in [infrastructure/runtime/.env.example](../../infrastructure/runtime/.env.example) and [infrastructure/runtime/versions.lock.json](../../infrastructure/runtime/versions.lock.json); validation is enforced by `scripts/validate-pins.py`. Supporting image digests were resolved from local manifests on 2026-12-23 and remain candidate pins pending runtime acceptance.

## Monitoring

- `bash scripts/monitor.sh` checks base container status, health, restarts and host filesystem usage (warns at >=85%), then prints `docker stats` for base containers. `--tunnel` additionally checks loopback tunnel readiness.
- `bash scripts/smoke.sh` checks MariaDB `SELECT 1`, isolated Keycloak and Documenso PostgreSQL logins, cross-database access denial, Redis PONG and Mailpit readiness.
- `bash scripts/scheduled.sh monitor [--tunnel]` and `scheduled.sh backup [--local|--remote]` write private dated logs under `.local/logs/` and fail non-zero for scheduler alerting. No scheduler is installed automatically.
- Custom Frappe health checks are exposed by the candidate image (`phase1.py health` etc.) and invoked by the host-side `frappe.py health`; candidate runtime execution remains blocked.
- Logs remain local Docker logs; no external observability/alert destination is assumed or configured. Configure a private local alert delivery mechanism before relying on schedules.

## Capacity gate

`bash scripts/capacity.sh [--require]` is non-destructive and reports Docker OS/architecture, CPUs, Docker memory, host disk free/used near the checkout, and `docker system df` when Docker is available. Default minimums are 6 GiB Docker memory and 12 GiB free disk. `--require` exits non-zero below minimums; `preflight.sh` reports a warning and `init.sh` validates Compose configuration. The runtime README recommends roughly 16 GB RAM and sufficient disk for the eventual combined stack. Thresholds can be overridden for an approved host with `PROINSPECT_MIN_FREE_DISK_GIB` and `PROINSPECT_MIN_DOCKER_MEM_GIB`.

Read-only measurement on the local macOS host on 2026-12-23:

- Docker engine `linux/aarch64`, 4 CPUs, 4,107,075,584 bytes Docker memory (3916 MiB, ~3.83 GiB) — below the 6 GiB minimum.
- Host filesystem: read-only probes observed roughly 5.4–5.7 GiB free with 98% used — below the 12 GiB minimum.
- Existing 11 GB Frappe image layers must be preserved; do not prune Docker to create space.

## Failure handling

- Do not run `docker compose down -v`, `docker volume prune`, `docker system prune`, or delete volumes/networks to recover.
- Docker Desktop (macOS) must be running and the host awake for tunnel availability; Cloudflare cannot keep an offline origin online.
- A hung Flow supervisor may not be restarted by health failure alone; follow the Flow controller instructions in `infrastructure/frappe/phase1.py` and the results doc rather than launching a second daemon.
- In case of suspected credential exposure, stop, revoke/rotate the credential, preserve private diagnostics, and record the incident privately; deleting Git history is insufficient.
- Change and incident handling steps are summarised in [CHANGE_AND_INCIDENT_MANAGEMENT.md](CHANGE_AND_INCIDENT_MANAGEMENT.md).
