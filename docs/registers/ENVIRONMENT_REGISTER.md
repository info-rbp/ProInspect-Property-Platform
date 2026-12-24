# Environment register

Status reconciled **2026-12-24** against `main` at `7525f89b21d2d7d1dc425cc3f21ce97819cc4c9e` and the expanded application work (combined expanded candidate run `51519890287`). Earlier closeout rows are retained as historical evidence. This register does not authorise changes to any live Cloudflare, DNS, tunnel, GitHub environment or existing Docker resource. Read-only inspection only; no live mutation of Cloudflare/DNS/existing Docker was made by this work (owner action disconnected Workers Builds externally).

## Repository and baseline

| Item | Value |
| --- | --- |
| Repository | `info-rbp/ProInspect-Property-Platform` (public; visibility must not be changed by automation) |
| Branch / base | `main` at `7525f89b21d2d7d1dc425cc3f21ce97819cc4c9e` (expanded application PRs merged; see [phase1-application-expansion-results.md](../implementation/phase1-application-expansion-results.md)) |
| Work state | Historical Phase 1 closeout merged through PR #14; expanded Phase 1 application work completed through combined expanded candidate run `51519890287` (head `7525f89b21d2d7d1dc425cc3f21ce97819cc4c9e`, digest `sha256:6417bb4d…`, job `159220963080`); Cloudflare Worker and foundation operational; see [phase1-application-expansion-results.md](../implementation/phase1-application-expansion-results.md) and [phase1-expansion-implementation-plan.md](../implementation/phase1-expansion-implementation-plan.md). |
| Expanded candidate | Combined remote ARM64 candidate run `51519890287` (head `7525f89b21d2d7d1dc425cc3f21ce97819cc4c9e`, job `159220963080`, immutable tag `sha-7525f89b21d2d7d1dc425cc3f21ce97819cc4c9e`, digest `sha256:6417bb4d4d2962cfb7274db867b3ee5fea444024c5cdb84e8a9286113e4ed70c`); expanded apps (Wiki, Payments, Learning, AU Localisation, Builder) built, installed, migrated and published acceptance; Doc Intelligence/DocStudio excluded from the combined candidate operational scope | `ghcr.io/info-rbp/proinspect-frappe@sha256:5e043088f96e9d177ed5323053222db2b4213b5d84dc306d87cadc818999774c` (preserve) |
| Previous accepted candidate | `ghcr.io/info-rbp/proinspect-frappe:sha-efa21af42bc046364bca6107866f27cbb35bf2e0` digest `sha256:2e9511aaefcba882118590bb29039d0427a679402805c97452e9f3e8ab6527f9`, workflow run `51368081182` (preserve; not promoted to `16-dev`) |
| Historical build evidence | Source commit `b596cff7dc295b803d1ab4000aaed814d1344e05`; workflow run `51263508606`; `verified-build.json` unchanged |
| Historical local tag | `proinspect/frappe:16-verified-baseline` (must be retained) |
| Installed baseline applications | Frappe 16.68.0, ERPNext 16.64.0, HRMS 16.61.0, CRM 16.10.0, Helpdesk 16.3.0, Insights 3.52.2, Telephony 0.0.1, Flow 0.1.31 |
| Candidate build inputs | `Containerfile`, `apps.json`, `sources.lock.json`, `python.lock`, `lock.py`, `phase1.py`, `patches/`; expanded lock adds Wiki, Payments, Learning, Australian Localisation, Builder, Doc Intelligence, DocStudio in approved batches |
| Candidate custom app | `services/frappe/proinspect_connect` expanded with document-control, specification-retrieval, payment and learning technical foundations; installed and accepted in candidate run `51368081182`; expanded scope verified by expanded candidate run `51519890287` (OB-22 closed) |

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
| Cloudflare Worker | `proinspect-property-platform`, single development environment; deploy via `.github/workflows/worker-deploy.yml` on `main` (protected environment `cloudflare-development`; secret `CLOUDFLARE_API_TOKEN` set; runs `51481479869` and `51482857508` succeeded). Active version `715f44f6-4d16-40c9-89f6-d25bf8e61342` (deployment `eb0fe3a0…`, `2026-12-24T01:32:14Z`) from final Workers Builds run before owner disconnection; Workers Builds trigger deleted `2026-12-24T01:38:37Z`, trigger list empty (OB-21 closed). Manual fallback `npm run deploy` requires separate local auth |
| D1 | Dedicated remote database bound as `DB`; technical migration `0001_platform_foundation` applied 2026-12-23 (no business schema); 10 of 10 Free database slots in use |
| R2 documents | Private Standard bucket bound as `DOCUMENTS`; initial empty/private verification recorded |
| R2 backups | Separate private Standard bucket, not bound to the Worker |
| Cloudflare domains | Twelve custom domains enabled and verified 2026-12-23, including `test-contractors`. Prior record listed 11: `test`, `test-admin`, `test-clients`, `test-tenants`, `test-leasing`, `test-bookings`, `test-onboarding`, `test-api`, `test-auth`, `test-frappe`, `test-sign` under `proinspect.systems` |
| Candidate registry | Declares 12 unique hosts: the 11 above plus `test-contractors.proinspect.systems`; this 12th host is not recorded as configured in Cloudflare |
| Canonical domain | Discrepancy between `proinspect.system` and `proinspect.systems` unresolved; do not treat either as final beyond existing recorded test configuration |
| Tunnel | Dedicated remote-managed tunnel recorded with three ingress rules; token not configured locally here; tunnel not connected or modified in closeout |
| Cloudflare deployment | Current Worker version `715f44f6-4d16-40c9-89f6-d25bf8e61342` at 100% (source commit `655f22a`, docs-only change from `49171e7`); health, features and shells re-verified 2026-12-24; 12 custom domains enabled; D1/R2 bindings verified. Historical versions `e841f061`/`ce4affc7`/`b1dab9b4`/`6ce8c236` retained as history |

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
| Python | 3.14.3 (expanded lock resolution uses `--python-version 3.14`) |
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
- Candidate Frappe image / `proinspect_connect` installation / migration / cutover (only for the expanded applications in the combined expanded candidate run `51519890287`; Doc Intelligence/DocStudio excluded).
- Remote backup restic repository, D1 export, document copy, scheduler/alerting and tunnel connector.
