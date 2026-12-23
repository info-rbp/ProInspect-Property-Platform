# Local supporting runtime

Phase 1.3 — one local computer, one dedicated Cloudflare development environment. No hosting purchase. Docker Linux containers run MariaDB, PostgreSQL, Redis cache/queue and Mailpit; optional Compose overlays add the Cloudflare tunnel or opt-in `identity` (Keycloak) and `signing` (Documenso) profiles. The Frappe application topology is in `compose.frappe.yaml` (project `proinspect-frappe`). No database, identity, signing or tunnel port is published to host interfaces except the Frappe frontend on loopback and Mailpit UI on loopback as documented below. Docker administrator access is equivalent to host privilege; keep generated `.env` and `.local` private.

## Candidate status (2026-12-23)

Configuration, scripts and pinning are implemented and statically/unit tested. **Nothing was started, pulled, built, backed up or restored live during the 2026-12-23 closeout.** The existing operational Frappe environment (`proinspect-frappe`, `proinspect-runtime`, network `proinspect-runtime-frappe`, volume `proinspect-frappe_sites`, site `test-frappe.proinspect.systems`, local `http://127.0.0.1:8081` → `8080`) is preserved untouched.

The read-only capacity gate currently fails on this host: Docker memory ~3.83 GiB (minimum 6 GiB) and host disk ~5.4–5.7 GiB free at 98% used (minimum 12 GiB). Do not pull/build/start the combined stack or prune existing images/volumes until capacity is resolved. See [CAPACITY_AND_PREFLIGHT.md](../../docs/operations/CAPACITY_AND_PREFLIGHT.md) and [OPEN_BLOCKERS_REGISTER.md](../../docs/registers/OPEN_BLOCKERS_REGISTER.md).

## Files and image pins

- `compose.yaml` — base runtime (`mariadb`, `postgres`, `redis-cache`, `redis-queue`, `mailpit`) plus opt-in profiles `identity` (`keycloak`) and `signing` (`documenso`).
- `compose.tunnel.yaml` — optional tunnel overlay (token read from private local env, not committed).
- `compose.frappe.yaml` + `frappe.env.example` — candidate Frappe application topology using an accepted GHCR digest.
- `.env.example` / `versions.lock.json` — immutable published image digests for MariaDB, PostgreSQL, Redis, Mailpit, cloudflared, Keycloak 26.8.4 and Documenso v2.23.1. `validate-pins.py` enforces pinned references (no `:latest`), `.env.example`/lock consistency, placeholder-only secrets, no published database/identity/signing ports and realm hardening.
- `keycloak/realm-proinspect.json` — hardened candidate realm and public client.
- `database/postgres-init.sh` — creates isolated `proinspect_keycloak` and `proinspect_documenso` roles/databases on first empty PostgreSQL volume (PUBLIC connect revoked).
- `backups/` — private backup env example/export script; `monitoring/` — monitoring notes; `networking/CUTOVER.md` — per-host tunnel cutover procedure.

## Prerequisites

Git, Docker Engine/Compose v2 on Linux, or Docker Desktop with Linux containers on macOS/Windows (WSL2 Bash on Windows), Python 3, curl, OpenSSL (for the optional local synthetic Documenso certificate), and storage/RAM for the eventual combined stack (roughly 16 GB RAM and sufficient disk recommended; capacity gate minimums are 6 GiB Docker memory and 12 GiB free disk). Shell scripts are Bash/POSIX; run them with `bash` even though macOS defaults to zsh. Check host architecture against selected images: candidate Frappe defaults to `linux/arm64`; AMD64 requires separately tested inputs/digests.

## Operator quick start (authorized environment only; not run in closeout)

```bash
bash -c '
  set -euo pipefail
  cd infrastructure/runtime
  bash scripts/capacity.sh --require
  bash scripts/preflight.sh
  bash scripts/init.sh
  python3 scripts/validate-pins.py
  python3 scripts/validate-compose.py
  bash scripts/pull-images.sh
  bash scripts/start.sh
  bash scripts/smoke.sh
  bash scripts/monitor.sh
  bash scripts/backup.sh --local
'
```

- `capacity.sh [--require]` is non-destructive and exits non-zero with `--require` below minimums; `preflight.sh` warns on capacity and checks Docker/Compose. `init.sh` generates missing `.env`/`.local` secrets/certificate without overwriting existing values and validates pins/Compose with a synthetic env.
- `pull-images.sh` pulls the pinned images and records resolution evidence in ignored `.local/image-digests.tsv`; it does not start services. `start.sh` brings up the base services without removing volumes.
- `smoke.sh` checks MariaDB, both isolated PostgreSQL databases/roles and cross-database denial, Redis cache/queue and Mailpit. `monitor.sh` reports status/health/restarts/disk and optional `--tunnel`; `scheduled.sh` writes private logs but installs no scheduler.
- Keycloak/Documenso profiles are opt-in and gated: `bash scripts/setup-keycloak.sh --apply --with-test-fixtures`, `bash scripts/test-keycloak-integration.sh`, `bash scripts/setup-documenso.sh --apply`, `bash scripts/test-documenso-integration.sh`. Never run these without authorization/capacity; they were not executed in closeout. See [Keycloak](../../docs/integrations/KEYCLOAK.md) and [Documenso](../../docs/integrations/DOCUMENSO.md) guides.
- Frappe uses the separately gated `python3 scripts/frappe.py ...` CLI and `compose.frappe.yaml`; follow the 24-step [DEPLOYMENT_SEQUENCE.md](../../docs/operations/DEPLOYMENT_SEQUENCE.md). Never point disposable `frappe_ci.py --apply` at the existing site.
- Backup manifests: `backup.sh --local` also writes `manifest.json`/`SHA256SUMS`; verify with `bash scripts/restore-check.sh --local <snapshot>` and rehearse only disposable PostgreSQL databases with `bash scripts/restore-drill.sh <snapshot>`. Remote encrypted backup requires private `.local/backup.env` and fails closed when missing. See [BACKUP_AND_RECOVERY.md](../../docs/operations/BACKUP_AND_RECOVERY.md).

Never run `docker compose down -v`, `docker volume prune`, `docker system prune` or delete existing volumes/networks on this stack. Preserve `proinspect-frappe`, `proinspect-runtime`, `proinspect-runtime-frappe`, `proinspect-frappe_sites` and historical images. Mailpit UI is available at `http://127.0.0.1:8025`; captured mail is not delivered. To deploy future approved base updates, review the latest main SHA and run `bash scripts/deploy.sh <reviewed SHA>`; it fetches and fast-forwards only, uses existing images without automatic pulls, and does not run application migrations. The public repository has no privileged self-hosted runner.

See [phase1-closeout-results.md](../../docs/implementation/phase1-closeout-results.md), [OPERATIONS_AND_MONITORING.md](../../docs/operations/OPERATIONS_AND_MONITORING.md), [SECURITY_AND_SECRETS.md](../../docs/operations/SECURITY_AND_SECRETS.md) and [runtime acceptance status](../../docs/runtime/ACCEPTANCE.md).
