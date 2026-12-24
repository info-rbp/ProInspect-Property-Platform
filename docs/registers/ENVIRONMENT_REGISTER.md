# Environment register

Status as observed/recorded on 2026-12-23. This register does not authorise changes to any live Cloudflare, DNS, tunnel, GitHub environment or existing Docker resource. Read-only inspection only; no live mutation was performed during the Phase 1 closeout.

## Repository and baseline

| Item | Value |
| --- | --- |
| Repository | `info-rbp/ProInspect-Property-Platform` (public; visibility must not be changed by automation) |
| Branch / base | `phase1/infrastructure-consolidation` on top of `main` at `26798cbeaf8e6b22652a1f628bd12663b42324fd` |
| Work state | Phase 1 Cloudflare implementation committed to this branch and submitted as a PR to `main` (2026-12-24); merge only after CI passes. Cloudflare Worker live on development (2026-12-23); see [results](../implementation/phase1-cloudflare-deployment-results.md). |
| Historical verified image | `ghcr.io/info-rbp/proinspect-frappe@sha256:5e043088f96e9d177ed5323053222db2b4213b5d84dc306d87cadc818999774c` |
| Historical build evidence | Source commit `b596cff7dc295b803d1ab4000aaed814d1344e05`; workflow run `51263508606`; `verified-build.json` unchanged |
| Historical local tag | `proinspect/frappe:16-verified-baseline` (must be retained) |
| Installed baseline applications | Frappe 16.68.0, ERPNext 16.64.0, HRMS 16.61.0, CRM 16.10.0, Helpdesk 16.3.0, Insights 3.52.2, Telephony 0.0.1, Flow 0.1.31 |
| Candidate build inputs | `Containerfile`, `apps.json`, `sources.lock.json`, `python.lock` (candidate; not built/published) |
| Candidate custom app | `services/frappe/proinspect_connect` included in `sources.lock.json` `localApps` and candidate build inputs; not in the historical verified image and not installed on any site |

## Existing Frappe runtime to preserve

These resources were identified in the Phase 1 infrastructure work and must not be deleted, recreated or pruned:

- Containers: `proinspect-frappe`, `proinspect-runtime`
- Project/network: `proinspect-frappe`, shared network `proinspect-runtime-frappe`
- Persistent volume: `proinspect-frappe_sites`; disposable Flow socket volume: `proinspect-frappe_flow-runtime`
- Site: `test-frappe.proinspect.systems`
- Local entry: `http://127.0.0.1:8081` → container port `8080`
- Services: MariaDB, PostgreSQL, Redis cache, Redis queue, Mailpit (shared runtime project `proinspect-runtime`)
- Do not run `docker compose down -v`, `docker volume prune`, `docker system prune`, reinstall the site or delete the 11 GB image layers.

No container, volume, network, database, site or credential was changed, started, stopped or backed up during the 2026-12-23 closeout. No candidate image was pulled or built.

## Single remote development environment (existing evidence)

The following was recorded in repository documentation before this closeout and was not re-verified or mutated here:

| Resource | Recorded state |
| --- | --- |
| Cloudflare Worker | `proinspect-property-platform`, single development environment; deploy via `.github/workflows/worker-deploy.yml` on `main` (protected environment `cloudflare-development`; secret `CLOUDFLARE_API_TOKEN` set; last run `51481479869`, version `ce4affc7`); manual fallback `npm run deploy`. Workers Builds Git connection must be disconnected (OB-21) |
| D1 | Dedicated remote database bound as `DB`; technical migration `0001_platform_foundation` applied 2026-12-23 (no business schema); 10 of 10 Free database slots in use |
| R2 documents | Private Standard bucket bound as `DOCUMENTS`; initial empty/private verification recorded |
| R2 backups | Separate private Standard bucket, not bound to the Worker |
| Cloudflare domains | Twelve custom domains enabled and verified 2026-12-23, including `test-contractors`. Prior record listed 11: `test`, `test-admin`, `test-clients`, `test-tenants`, `test-leasing`, `test-bookings`, `test-onboarding`, `test-api`, `test-auth`, `test-frappe`, `test-sign` under `proinspect.systems` |
| Candidate registry | Declares 12 unique hosts: the 11 above plus `test-contractors.proinspect.systems`; this 12th host is not recorded as configured in Cloudflare |
| Canonical domain | Discrepancy between `proinspect.system` and `proinspect.systems` unresolved; do not treat either as final beyond existing recorded test configuration |
| Tunnel | Dedicated remote-managed tunnel recorded with three ingress rules; token not configured locally here; tunnel not connected or modified in closeout |
| Cloudflare deployment | Worker `e841f061` live at 100% with `main` code (`b1cc833`, unchanged through `fa79b76`); health, shell, API and security header checks passed 2026-12-23 |

## Local development host (read-only measurements, 2026-12-23)

| Item | Observed value |
| --- | --- |
| Host | macOS 26.6.2 (Darwin arm64) |
| Repository checkout | `/Users/gianpaulocoletti/Development/ProInspect-Property-Platform` |
| Docker engine | Linux containers, `linux/aarch64`, 4 CPUs |
| Docker memory | 4,107,075,584 bytes ≈ 3.83 GiB (configured gate minimum 6 GiB — **below minimum**) |
| Host filesystem near runtime | ≈ 5.4–5.7 GiB available at 98% used across read-only probes (configured gate minimum 12 GiB — **below minimum**) |
| Existing Frappe image storage | ≈ 11 GB of historical image layers must be preserved; do not prune to make space |
| Node.js | v24.14.1 locally; repository target `.node-version` is 22 and `package.json` engines is `>=22.19.0 <23` |
| npm | 11.11.0 |
| Python | 3.15.3 |
| OpenSSL | 4.1.1 |
| ShellCheck | 0.12.0 |
| actionlint | 1.7.12 |
| Docker Compose | v5.8.1 |

The host cannot currently run the combined runtime stack under the configured capacity gate. See [CAPACITY_AND_PREFLIGHT.md](../operations/CAPACITY_AND_PREFLIGHT.md).

## Private local state (ignored, never commit/print)

- `infrastructure/runtime/.env` — generated local credentials; mode `0600`.
- `infrastructure/runtime/.local/` — private operator directory: `.local/frappe.env`, `.local/tunnel.env`, `.local/backup.env`, `.local/app-backup-paths.txt`, `.local/documenso-keys/cert.p12` (when generated), `.local/keycloak-frappe-client.env` and `.local/keycloak-test-user.env` (when setup scripts are run), `.local/image-digests.tsv`, `.local/backups/`, `.local/logs/`, `.local/restore/`.
- `.local` contents are excluded by `.gitignore`; raw dumps and realm exports are private and may be plaintext locally until encrypted/independently copied.
- Directory permissions `0700`; files generated with `0600` or equivalent.

## Runtime services not started or installed in this closeout

- Keycloak identity profile (candidate configuration only; PostgreSQL database/role script authored; no runtime/credentials created).
- Documenso signing profile (candidate configuration only; local synthetic certificate path authored; no runtime/admin/API token/webhook configured).
- Candidate Frappe image / `proinspect_connect` installation / migration / cutover.
- Remote backup restic repository, D1 export, document copy, scheduler/alerting and tunnel connector.
