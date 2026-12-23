# Phase 1 closeout results

Date: 2026-12-23  
Branch: `phase1/infrastructure-consolidation`  
Base: `main` at `26798cbeaf8e6b22652a1f628bd12663b42324fd` (all Phase 1 changes remain uncommitted)  
Status: **candidate closeout, not deployment acceptance**

This report records what was actually implemented, executed and observed during the Phase 1 completion work. It does not claim a remote build, registry publication, live deployment, runtime integration, backup/restore rehearsal, Cloudflare/DNS/tunnel change, site cutover or acceptance of blocked workstreams. The generated 32-check matrix is [phase1-acceptance-report.md](phase1-acceptance-report.md); the evidence detail is in the [acceptance evidence register](../registers/ACCEPTANCE_EVIDENCE_REGISTER.md), remaining blockers are in the [open blockers register](../registers/OPEN_BLOCKERS_REGISTER.md), and operator steps are in the 24-step [deployment sequence](../operations/DEPLOYMENT_SEQUENCE.md) (not executed).

## Classification

| Class | Meaning in this closeout | Items |
| --- | --- | --- |
| Locally implemented and verified | Code/configuration exists and passed local static/unit checks or local loopback runtime where stated; not live deployment evidence. | A1–A4, B1, C1–C2, D1–D2, E1, F1–F2, G1–G2, H1–H2, J1; plus C4 implemented (not runtime-applied) |
| Staging-ready, awaiting external prerequisites | Authored, reviewed locally and gated, but not executed because the required image, credentials, capacity, protected environment or approval is absent. | Candidate image inputs/locks (A6), runtime image pins and profile configs, Keycloak/Documenso setup and integration scripts, candidate Frappe CLI and disposable acceptance automation, backup/restore tooling, deployment runbook |
| Historical/external evidence only | Recorded before this closeout and not re-executed here. | Historical verified Frappe image baseline (digest, commit, workflow run, installed apps); Cloudflare D1/R2 provisioning and bindings (G3) |
| Blocked | Required runtime or external execution not performed; no acceptance status is claimed. | A5, A6, B2, C3, D3, E2, F3, G4, H3, H4, I1, I2 |
| Out of scope for provider-free smoke acceptance | Requires separately approved provider credentials/test data. | B3 (paid model-provider Flow execution) |

## Phase 1 outcome by workstream

| Workstream | Candidate outcome | Honest evidence status |
| --- | --- | --- |
| A. Review and release | Historical verified baseline preserved; candidate source/Python locks audited; runtime image pins and secret placeholders validated; release workflow has candidate/accept/approve channels with immutable commit-tag publication and no rebuild in accept/approve. | A1–A4 statically validated; A5 protected environments and A6 remote ARM64 build/publication blocked. No workflow dispatched, no GHCR push, no `16-dev` movement. |
| B. Flow Server | Permanent supervised Flow lifecycle with `procps` in the candidate image, shared disposable socket volume, flock/ownership/live-listener guards, callback and Redis configuration. | B1 statically validated (6/6 phase1 tests, Compose validation, ShellCheck); B2 runtime acceptance blocked on candidate image/disposable site; B3 N/A. |
| C. Keycloak | Opt-in `identity` profile pinned to Keycloak 26.8.4 digest with PostgreSQL-backed least-privilege role; hardened realm with public PKCE client and non-committed confidential Frappe client; synthetic-only setup/test scripts; native Frappe Social Login Key setup code. | C1–C2 statically validated; C4 implemented (not applied); C3 runtime blocked — profile not started, no fixtures or tokens created. |
| D. Documenso | Opt-in `signing` profile pinned to Documenso v2.23.1 digest with dedicated PostgreSQL role; local synthetic self-signed certificate path; verified webhook adapters (v1 secret and v2 Standard Webhooks) that ignore unknown events and avoid raw payload persistence. | D1–D2 statically validated; D3 runtime/certificate readiness/admin/API token/webhook/signing lifecycle blocked — profile not started, no document/email sent. |
| E. ProInspect Connect | Technical Frappe app staged outside image/site: canonical contracts, disabled-by-default feature flags, technical DocTypes, versioned health/capabilities endpoints, verified Documenso webhook receiver, provider adapters, SSO setup module, migration patch; 12 offline tests. | E1 statically validated (12/12 offline Python tests); E2 image inclusion/site install/runtime blocked — app is absent from `Containerfile`, `apps.json`, `python.lock` and every site. |
| F. Shared frontend shells | Eight disabled static ESM shells (including `contractor-portal`) with matching manifests/configs, shared registry, app shell and design-system helpers; deterministic `build:apps`; loopback-only local preview server. | F1 statically validated; F2 runtime-tested locally for preview health/apps/routes/404/405; F3 browser E2E/real authentication/business UI blocked; ADR-011 framework selection remains proposed. |
| G. Cloudflare and storage | Private R2-compatible object store interface with validation/no-public-URL/no-credential guarantees; D1 technical foundation migration applied only to in-memory SQLite; existing Cloudflare bindings preserved as historical external evidence. | G1–G2 statically validated; G3 externally validated historical evidence; G4 live Cloudflare/DNS/tunnel cutover and independent R2 document backup blocked. |
| H. Security and recovery | Secrets kept in ignored local paths; redaction/request-correlation tests; backup manifest and tamper/checksum verification; isolated PostgreSQL restore drill tooling restricted to disposable databases; capacity gate; security and backup runbooks. | H1–H2 statically validated; H3 capacity/live backup/restore blocked; H4 independent encrypted R2 restic/D1/document backup blocked. |
| I. Acceptance and deployment | 24-step Bash/macOS-compatible deployment sequence; candidate disposable-site acceptance automation and operator gates authored. | I1–I2 blocked: no candidate image, no site acceptance, no promotion, no cutover. |
| J. Documentation and closeout | This closeout report, 32-check acceptance report, requirements/risk/environment/dependency/licensing/evidence/blocker registers, integration guides, architecture/operations/security/capacity docs and 24-step deployment sequence. | J1 statically validated (report present and 24 numbered runbook steps). |

## Executed local verification (2026-12-23)

All commands below were executed from the repository root on the host unless noted. No Docker container, image, volume, network, database, site, Cloudflare resource or GitHub setting was changed.

| Command | Actual observed outcome |
| --- | --- |
| `npm ci --no-audit --no-fund` | Installed 73 locked packages after syncing `package-lock.json` for the new `@proinspect/api-foundation` and `@proinspect/storage` workspaces; npm emitted an `EBADENGINE` warning on Node 24.14.1 because the project targets Node 22. |
| `npm run build` with synthetic non-secret D1/R2 environment values | Passed: Core Worker built via Vite/cf (4 modules transformed; bundle `index.js` 0.84 kB). No deploy or dry-run dispatch was performed. |
| `npm test` | 36 tests, 36 pass, 0 fail, 0 skipped (Node v24.14.1, npm 11.11.0). |
| `npm run build:apps` | Built 8 static shells under ignored `dist/apps/` with deterministic SHA-256 checksums; all `enabled: false` / `businessFeaturesEnabled: false`. Checksums recorded in [FRONTEND_SHELLS.md](../architecture/FRONTEND_SHELLS.md). |
| `python3 infrastructure/frappe/lock.py audit` | Passed; audited exact source pins for Frappe, ERPNext, HRMS, CRM, Telephony, Helpdesk, Insights, plus `frappe_docker`/base image and Python constraints. |
| `python3 infrastructure/frappe/test_phase1.py` | 6 tests passed. |
| `python3 -m unittest discover -s services/frappe/proinspect_connect/tests -p 'test_*.py'` | 12 tests passed without a Frappe site, database or Docker. |
| `python3 infrastructure/runtime/scripts/validate-pins.py` | Passed: runtime image pins, profiles, realm and secret placeholders valid. |
| `python3 infrastructure/runtime/scripts/validate-compose.py` | Passed: runtime, tunnel, identity and signing Compose profile combinations validate using a synthetic temporary environment (never reads private `.env`). |
| `python3 -m compileall -q infrastructure/frappe infrastructure/runtime/scripts services/frappe/proinspect_connect` | Passed (no compile errors). |
| `bash -n infrastructure/runtime/scripts/*.sh`; `sh -n infrastructure/runtime/database/postgres-init.sh` | Passed. |
| `shellcheck -x infrastructure/runtime/scripts/*.sh` | Exit 0. |
| `actionlint -shellcheck=` | Exit 0. |
| `sqlite3 :memory: '.read database/migrations/0001_platform_foundation.sql'` | Applied cleanly to disposable in-memory SQLite; technical tables only, feature flags default 0. Remote D1 untouched. |
| `git diff --check` | Exit 0. |
| Targeted secret-marker scan (same exclusions as `scripts/phase1-acceptance.mjs`) | No matches; this is a targeted marker scan, not an exhaustive secret history audit. |
| `git diff --quiet HEAD -- infrastructure/frappe/verified-build.json` + JSON print | Baseline file unchanged; digest `sha256:5e043088f96e9d177ed5323053222db2b4213b5d84dc306d87cadc818999774c`, commit `b596cff7dc295b803d1ab4000aaed814d1344e05`, workflow run `51263508606`. |
| `bash infrastructure/runtime/scripts/capacity.sh --require` (read-only probe) | Exit 1. Docker: `linux`, 4 CPUs, memory 3916 MiB (~3.83 GiB; minimum 6 GiB). Host disk: closeout probes observed roughly 5.4–5.7 GiB free at 98% used (well below the 12 GiB minimum); the generated acceptance report records the final read. |
| `node scripts/phase1-acceptance.mjs --write` | Generated 32 checks: **16 Statically validated, 12 Blocked, 1 Implemented, 1 Runtime-tested, 1 Externally validated, 1 N/A**. |

### 32-check acceptance summary

Blocked checks: **A5, A6, B2, C3, D3, E2, F3, G4, H3, H4, I1, I2**. N/A: **B3**. Implemented only (not runtime-applied): **C4**. Runtime-tested locally: **F2**. Externally validated historical evidence: **G3**. Remaining checks (16) are statically validated by the local checks above. See [phase1-acceptance-report.md](phase1-acceptance-report.md) for the exact generated rows.

## Environment observed

- Host: macOS 26.6.2 (Darwin arm64); Docker engine `linux/aarch64`, 4 CPUs, 4,107,075,584 bytes RAM (3916 MiB).
- Tools: Node v24.14.1 (repository target `.node-version` is 22 / engine `>=22.19.0 <23`; CI targets Node 22), npm 11.11.0, Python 3.15.3, OpenSSL 4.1.1, Docker Compose v5.8.1, ShellCheck 0.12.0, actionlint 1.7.12.
- Host capacity gate fails; see [CAPACITY_AND_PREFLIGHT.md](../operations/CAPACITY_AND_PREFLIGHT.md).
- Historical verified image and local tag `proinspect/frappe:16-verified-baseline` were not repulled, rebuilt, retagged or removed. The original Compose pair, containers, network, volumes, site and 11 GB historical image layers were not modified. No Docker prune/down/volume deletion was executed.

## Preserved historical baseline

- Image: `ghcr.io/info-rbp/proinspect-frappe@sha256:5e043088f96e9d177ed5323053222db2b4213b5d84dc306d87cadc818999774c`.
- Build commit `b596cff7dc295b803d1ab4000aaed814d1344e05`; workflow run `51263508606`; `infrastructure/frappe/verified-build.json` unchanged.
- Installed historical baseline: Frappe 16.68.0, ERPNext 16.64.0, HRMS 16.61.0, CRM 16.10.0, Helpdesk 16.3.0, Insights 3.52.2, Telephony 0.0.1, Flow 0.1.31.
- Existing resources preserved untouched: containers `proinspect-frappe` and `proinspect-runtime`; shared network `proinspect-runtime-frappe`; volume `proinspect-frappe_sites`; site `test-frappe.proinspect.systems`; local `http://127.0.0.1:8081` → `8080`; MariaDB/PostgreSQL/Redis/Mailpit services.
- The earlier [phase1-infrastructure-results.md](phase1-infrastructure-results.md) remains as detailed INF evidence with a reconciliation note; its prior workflow description is superseded by the candidate/accept/approve release controls and its earlier ShellCheck findings were fixed.

## Explicitly not executed or claimed

- No commit, push, merge, pull request, remote ARM64 image build, workflow dispatch, GHCR publication, `16-dev` promotion or deployment.
- No Keycloak or Documenso container start, database role creation, certificate generation, realm/user/API-token creation, document sending, signing or webhook end-to-end test.
- No `proinspect_connect` image inclusion, site installation, migration or runtime API/webhook test.
- No live `backup.sh`, `restore-check.sh`, `restore-drill.sh`, restic/rclone/D1 export/document-copy run, or restore sign-off.
- No Cloudflare Worker deployment, DNS/tunnel change, canonical-domain resolution or independent R2 backup verification.
- No browser E2E, real authentication, business UI, object-level authorisation on live endpoints or business workflow; no paid services, subscriptions or production certificates.
- No change to repository visibility, live DNS, GitHub protected environments, credentials or existing Frappe site/volumes.

## Open blockers and decisions required

All are tracked in [OPEN_BLOCKERS_REGISTER.md](../registers/OPEN_BLOCKERS_REGISTER.md):

1. Configure and verify GitHub protected environments `frappe-accepted` and `frappe-approved` (OB-01).
2. Authorize and run the protected ARM64 candidate build/publication with disposable seven-app site acceptance (OB-02, OB-07).
3. Resolve host capacity through approved cleanup/resource increase while preserving historical images and volumes (OB-03).
4. Run Keycloak identity setup/checks and Documenso signing setup/checks after authorization; validate licensing/legal requirements (OB-04, OB-05, OB-14).
5. Separately review candidate inclusion, locks/packaging and site install for `proinspect_connect` (OB-06).
6. Run live backup, manifest verify, isolated restore drill and independent encrypted backup with operator credentials (OB-09, OB-10).
7. Resolve canonical domain (`proinspect.system` vs `proinspect.systems`), contractor host routing and hosting/provider selection; execute Cloudflare/tunnel cutover only under separate approval (OB-11, OB-16).
8. Approve business requirements and frontend/UI decisions before any business module, real authentication or browser acceptance (OB-12, OB-13).
9. Complete digest promotion and existing-site cutover only through the authorized [24-step deployment sequence](../operations/DEPLOYMENT_SEQUENCE.md) after every gate passes (OB-08, OB-17).
10. Address dedicated build credential, monitoring/alerts and remaining register items (OB-15).

## Supporting documentation

- [32-check acceptance report](phase1-acceptance-report.md)
- [Acceptance evidence register](../registers/ACCEPTANCE_EVIDENCE_REGISTER.md)
- [Open blockers register](../registers/OPEN_BLOCKERS_REGISTER.md)
- [Requirements register](../registers/REQUIREMENTS_REGISTER.md)
- [Risk register](../registers/RISK_REGISTER.md)
- [Environment register](../registers/ENVIRONMENT_REGISTER.md)
- [Dependency register](../registers/DEPENDENCY_REGISTER.md)
- [Licensing register](../registers/LICENSING_REGISTER.md)
- [Deployment sequence](../operations/DEPLOYMENT_SEQUENCE.md)
- [Security and secrets](../operations/SECURITY_AND_SECRETS.md)
- [Capacity and preflight](../operations/CAPACITY_AND_PREFLIGHT.md)
- [Release controls](../operations/RELEASE_CONTROLS.md)
- [Backup and recovery](../operations/BACKUP_AND_RECOVERY.md)
- [Operations and monitoring](../operations/OPERATIONS_AND_MONITORING.md)
- [Change and incident management](../operations/CHANGE_AND_INCIDENT_MANAGEMENT.md)
- Integration guides: [Keycloak](../integrations/KEYCLOAK.md), [Documenso](../integrations/DOCUMENSO.md), [Frappe](../integrations/FRAPPE.md)
- Architecture details: [Frontend shells](../architecture/FRONTEND_SHELLS.md), [API and contracts](../architecture/API_AND_CONTRACTS.md), [Storage and Cloudflare](../architecture/STORAGE_AND_CLOUDFLARE.md), [Integration adapters](../architecture/INTEGRATION_ADAPTERS.md)

## Evidence handling

Future execution evidence must record the date, operator, commit/digest, exact command/run ID, summary output (no secrets), and affected environment in the [acceptance evidence register](../registers/ACCEPTANCE_EVIDENCE_REGISTER.md), then regenerate [phase1-acceptance-report.md](phase1-acceptance-report.md) with `node scripts/phase1-acceptance.mjs --write`. Do not promote historical `verified-build.json` evidence to a candidate and do not mark a blocked check complete without recorded runtime/external verification.
