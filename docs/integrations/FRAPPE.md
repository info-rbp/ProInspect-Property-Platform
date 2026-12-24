# Frappe integration guide

Status: historical verified baseline preserved; candidate build/runtime/Flow/custom-app work is authored and statically tested, but **no candidate image build, site install, migration, Flow runtime acceptance or cutover was executed** (A6, B2, E2, I1–I2 blocked). See [phase1-infrastructure-results.md](../implementation/phase1-infrastructure-results.md) for detailed infrastructure evidence and [DEPLOYMENT_SEQUENCE.md](../operations/DEPLOYMENT_SEQUENCE.md) for the 24-step operator runbook.

## Historical verified baseline (do not rewrite)

| Item | Recorded value |
| --- | --- |
| Image | `ghcr.io/info-rbp/proinspect-frappe@sha256:5e043088f96e9d177ed5323053222db2b4213b5d84dc306d87cadc818999774c` |
| Local historical tag | `proinspect/frappe:16-verified-baseline` |
| Source commit / workflow run | `b596cff7dc295b803d1ab4000aaed814d1344e05` / `51263508606` |
| Architecture | `linux/arm64` |
| Installed apps | Frappe 16.68.0, ERPNext 16.64.0, HRMS 16.61.0, CRM 16.10.0, Helpdesk 16.3.0, Insights 3.52.2, Telephony 0.0.1 |
| Flow | executable `/home/frappe/frappe-bench/env/bin/flow`, version 0.1.31; state `sites/flow-server`, site sessions/extensions `sites/<site>/private/flow/`, socket `/home/frappe/frappe-bench/flow-server/flow.sock` |
| Compatibility patches | `fix_helpdesk_email_import.py`, `fix_helpdesk_tag_color.py`; Telephony before Helpdesk; MariaDB utf8mb4/unicode_ci/skip client handshake/snapshot isolation off |
| Evidence file | [verified-build.json](../../infrastructure/frappe/verified-build.json) — unchanged; historical verification includes Flow `requires_review`, browser/backup-restore/production pending |

Existing operational environment to preserve (no destructive commands): project `proinspect-frappe`, shared runtime project `proinspect-runtime`, network `proinspect-runtime-frappe`, external volume `proinspect-frappe_sites`, containers `proinspect-frappe` and `proinspect-runtime`, site `test-frappe.proinspect.systems`, local `http://127.0.0.1:8081` → container `8080`, MariaDB/PostgreSQL/Redis/Mailpit, historical image layers (~11 GB). Never run `docker compose down -v`, volume/system prune or recreate/reinstall site outside an approved maintenance window.

## Candidate build inputs and locks

- Build files: [Containerfile](../../infrastructure/frappe/Containerfile), [apps.json](../../infrastructure/frappe/apps.json), [sources.lock.json](../../infrastructure/frappe/sources.lock.json), [python.lock](../../infrastructure/frappe/python.lock), [lock.py](../../infrastructure/frappe/lock.py), [phase1.py](../../infrastructure/frappe/phase1.py), patches.
- Exact candidate source commits/versions are in [DEPENDENCY_REGISTER.md](../registers/DEPENDENCY_REGISTER.md). `sources.lock.json` declares twelve pinned upstream apps plus local apps (`localApps`, currently `proinspect_connect`); `apps.json` remains upstream-only. `python.lock` has 269 observed ARM64 distributions (version pins; no artifact hashes — reproducibility risk). The custom app build backend is pinned to `flit_core==3.12.0` (version-pinned PEP 517 build requirement, not hash-locked).
- `lock.py audit` verifies exact app SHAs, installation order constraints, `frappe_docker` pin, base image digests and Python constraints; `lock.py verify` verifies installed distributions in a built bench (hosted build only). `frappe_ci.py --validate` checks CI compose config. Do not modify `verified-build.json` for a candidate; record candidate digest separately in workflow evidence/registers.
- Final image stage installs `procps` and returns to `frappe`; observed runtime UID/GID 1000/0. Flow lifecycle gate in `phase1.py` (copied into image): installed upstream serve calls `_stop` before `_prepare`; launcher takes inherited exclusive flock, requires managed ownership/file types, refuses a live listener before clearing stale PID/socket files, never signals recorded PID, uses PID namespaces and one foreground supervisor (`bench flow-server serve`), Docker restart policy, no second manual daemon. Hung-but-running daemon needs operator intervention.

## Candidate application topology

[compose.frappe.yaml](../../infrastructure/runtime/compose.frappe.yaml) and [frappe.env.example](../../infrastructure/runtime/frappe.env.example):

- Compose project `proinspect-frappe`, external network `proinspect-runtime-frappe`, external volume `proinspect-frappe_sites`, project-local socket volume `proinspect-frappe_flow-runtime` (disposable socket state at `/home/frappe/frappe-bench/flow-server`); persistent site content/secrets/sessions remain in sites volume.
- Services: `configurator` (persists flow supervisor mode/URL/Redis/callback routing, backend/webserver settings), `backend`, `flow` (entrypoint `env/bin/python /opt/phase1.py serve`, health check `/opt/phase1.py socket`), `frontend` (nginx, `127.0.0.1:${FRAPPE_PORT:-8081}:8080`, alias `frappe-frontend`), `websocket`, `queue-short`, `queue-long`, `scheduler`.
- `FRAPPE_IMAGE` must be an accepted digest; `FRAPPE_PLATFORM` defaults `linux/arm64`; `pull_policy: never`; Compose validated statically by `validate-compose.py`. `16-dev`/`sha-*` dereferences are rejected in compose file; deployment selects immutable digest.
- MariaDB at `mariadb:3306` with shared utf8mb4 settings; Redis cache `redis-cache:6379`; Redis queue `redis-queue:6379`; Redis socketio uses queue for compatibility; backend internal `backend:8000`; `X-Frappe-Site-Name` provided for callback auth.
- Flow acceptance must cover `ps`, flow version, two install passes/exact installed set, migration, backend/frontend ping, Socket.IO handshake, scheduler lock/enabled, both queues processing jobs, five socket clients, callback rejection + authenticated dispatch, synthetic Redis event delivery, repeat health after Flow restart, Desk/HRMS/CRM/Helpdesk/Insights entry points and backup/restore. **Not executed locally (B2/I1).**

## Release channels (implemented, not dispatched)

[.github/workflows/build-frappe.yml](../../.github/workflows/build-frappe.yml) and [RELEASE_CONTROLS.md](../operations/RELEASE_CONTROLS.md):

| Channel | Trigger | Environment | Effect |
| --- | --- | --- | --- |
| `candidate` | push to `main` on build-input paths or manual `workflow_dispatch channel=candidate` | none (job permissions `packages: write`) | Native ARM64 build, lock/unit checks, disposable site acceptance via `frappe_ci.py --apply` for the complete intended application set (manifest `apps` plus `localApps`), image ID match, GHCR login after acceptance, publish only immutable `sha-<GITHUB_SHA>` if absent; never touches `16-dev`; logs/evidence artifacts; minimum 30/3-day evidence retention |
| `accept` | manual `workflow_dispatch channel=accept` with `digest` | protected `frappe-accepted` (reviewers external prerequisite) | Validate digest format and registry existence via `imagetools inspect`; record acceptance artifact; no build/retag/push |
| `approve` | manual `workflow_dispatch channel=approve` with `digest` | protected `frappe-approved` (reviewers external prerequisite) | Validate digest and existence; promote existing digest to `16-dev` via `imagetools create`; no rebuild |

Workflows use least-privilege permissions and SHA-pinned actions. Actions run on GitHub-hosted ARM64 runner only; no privileged self-hosted runner. Protected environment configuration is external and unverified (OB-01); no workflow was dispatched here (OB-02).

## Operator CLI and gates

`scripts/frappe.py` (Bash/macOS-compatible; see `--help`/`plan`/`--validate` in code) gates mutations: every mutating command requires `--apply`; site/volume/image/maintenance/backup/checksum/migration/recovery/health gates are separate; `restore` requires `--recovery-tested`, `--backup-id` and `--confirm-site`; `rollback` image-only requires `--schema-compatible`, restore from first cutover uses `--legacy` with historical image + local compose. `scripts/frappe_ci.py --apply` runs disposable hosted acceptance with random project/credentials/isolated volumes/network/no published ports and cleanup scoped to that project. Never point disposable CI scripts at the existing site.

Rollback rules: image-only only between schema-compatible releases; database restore replaces current data and requires freeze/explicit authorization/matching digest; never delete volumes; preserve backups/logs; reconcile in isolated infrastructure if recovery disputed. See [phase1-infrastructure-results.md](../implementation/phase1-infrastructure-results.md) rollback section.

## Candidate custom app inclusion: ProInspect Connect

Location [services/frappe/proinspect_connect](../../services/frappe/proinspect_connect/README.md). Phase 1 technical only:

- canonical envelopes/request IDs/redaction/idempotency helpers/rate limiter/fail-closed feature flags default off (`core.api.v1`, `integrations.keycloak`, `integrations.documenso`);
- DocTypes: `PI Feature Flag`, `PI Audit Event`, `PI Idempotency Record`, `PI Webhook Event` (technical only);
- versioned endpoints `proinspect_connect.api.v1.health` (guest liveness, no integration details) and `capabilities` (authenticated; known flags default false); webhook endpoint `api.webhooks.documenso`;
- adapters for Keycloak/Documenso disabled by default; setup module for native Social Login Key; patch `v0_1.ensure_defaults` inserts disabled flags; hooks `after_install`/`after_migrate`;
- 12 offline unit tests pass without a site.

**Included in candidate build inputs**: declared under `sources.lock.json` `localApps`, copied into `/tmp/local-apps` by the Containerfile, installed editable by `lock.py install-local-apps` (build backend pinned `flit_core==3.12.0`), verified by `lock.py verify` and `/opt/phase1.py verify-image`, included in build asset compilation and disposable site acceptance. `lock.py`/`phase1.py` derive the complete intended application set from the manifest without a hardcoded app count (legacy restore may pass `PROINSPECT_EXPECTED_APPS` for upstream-only checks). No candidate image has been built/published and no site has it installed (E2/OB-06); installation/migration occurs only through an authorized candidate upgrade and requires disposable acceptance of the full set.

## Backups and restore

- Local runtime snapshot via `scripts/backup.sh --local` (MariaDB dump, PostgreSQL globals + Keycloak/Documenso dumps, optional Keycloak realm export `--users skip`, git commit, manifest/SHA256SUMS); remote mode adds D1 export, read-only document copy and encrypted restic backup using private `.local/backup.env`.
- Once candidate deployed, native Frappe site backup is gated through `frappe.py backup --apply`; register approved native backup paths in `.local/app-backup-paths.txt`; never copy live database volume.
- Restore tool: `restore-check.sh --local <snapshot>`, `restore-check.sh` (restic retrieval/check), `restore-drill.sh [snapshot]` (disposable PostgreSQL DBs only). None executed live in closeout (H3/H4/OB-09/OB-10); only synthetic manifest tests and SQLite migration parse executed.

## Key evidence and open blockers

See [phase1-infrastructure-results.md](../implementation/phase1-infrastructure-results.md), [phase1-infrastructure-consolidation.md](../implementation/phase1-infrastructure-consolidation.md), [OPEN_BLOCKERS_REGISTER.md](../registers/OPEN_BLOCKERS_REGISTER.md). Open: protected environments, candidate build/publication, capacity, Flow/site acceptance, custom app inclusion, promotion/cutover, live backup/restore, Cloudflare tunnel/domain, business requirements, licensing/legal, dedicated build credential.
