# Local supporting runtime
Phase 1.3 — one local computer, one dedicated Cloudflare development environment. No hosting purchase. Docker Linux containers run MariaDB, PostgreSQL, Redis cache/queue and Mailpit; the optional tunnel overlay connects the three future service origins. Frappe, Keycloak and Documenso application images/site configuration are intentionally deferred to Phases 1.4/1.5. No databases are published to host interfaces. Docker administrator access is equivalent to host privilege; keep generated .env and .local private.

## Quick start
Install Git, Docker Engine/Compose v2 on Linux (or Docker Desktop with Linux containers on macOS/Windows; use WSL2 bash on Windows), Python 3 and curl. Allow roughly 16 GB RAM and sufficient disk for the eventual combined stack; check host architecture against selected app images (Frappe upstream may require amd64). Allocate Docker VM resources accordingly.
```sh
git clone https://github.com/info-rbp/ProInspect-Property-Platform.git
cd ProInspect-Property-Platform/infrastructure/runtime
bash scripts/preflight.sh
bash scripts/init.sh
# Review candidate database/image versions before creating persistent volumes.
bash scripts/pull-images.sh
bash scripts/start.sh
bash scripts/monitor.sh
bash scripts/backup.sh --local
```
MariaDB 11.8/Redis 8.6 are candidate Frappe v16 baseline; PostgreSQL 17 is supported by Keycloak and meets Documenso's PostgreSQL 14+ requirement. Final application compatibility/pinning is required before Phase 1.4/1.5; do not switch database major versions on existing volumes. Mailpit and cloudflared candidate tags are resolved locally by pull-images.sh; record actual digests and pin after testing. Never run docker compose down -v or volume prune on this stack.

See networking/CUTOVER.md for the existing Cloudflare tunnel; start connector after placing token locally. See backups/README.md and monitoring/README.md for encrypted backup configuration and scheduling. Local database passwords are randomly generated once; rerunning init preserves them. Mailpit is available at http://127.0.0.1:8025; SMTP mail is captured, not delivered. No app credentials or tunnel token are committed. To deploy future approved base updates, review latest main SHA, then run bash scripts/deploy.sh <reviewed SHA>. It fetches and fast-forwards only, uses existing images without automatic pulls, and does not run application migrations. The public repository does not have a privileged self-hosted runner.

Current validation is through hosted GitHub CI with disposable credentials and containers; your local computer must pass preflight, database checks, persistence, tunnel readiness, backup and recovery tests before runtime acceptance. Existing public Worker placeholders remain until origin cutover.
