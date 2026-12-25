# Acceptance evidence register

> **Reconciliation note (2026-12-24):** The body below preserves the historical 2026-12-23 closeout snapshot. Later evidence supersedes its stale statements: GitHub environments `frappe-accepted`/`frappe-approved` are configured and verified (OB-01 closed by configuration); candidate run `51368081182` built and published immutable digest `sha256:2e9511aaefcba882118590bb29039d0427a679402805c97452e9f3e8ab6527f9` with successful disposable-site acceptance; Cloudflare deployment runs `51481479869` and `51482857508` succeeded; Workers Builds disconnection was verified (OB-21 closed); active Worker version `715f44f6-4d16-40c9-89f6-d25bf8e61342`; all 12 hosts verified. Expanded application acceptance is recorded in [APPLICATION_ACCEPTANCE_REGISTER.md](APPLICATION_ACCEPTANCE_REGISTER.md) and [phase1-application-expansion-results.md](../implementation/phase1-application-expansion-results.md). The combined expanded candidate (run `51519890287`, head `7525f89b21d2d7d1dc425cc3f21ce97819cc4c9e`, digest `sha256:6417bb4d4d2962cfb7274db867b3ee5fea444024c5cdb84e8a9286113e4ed70c`, job `159220963080`) is recorded in the expanded application tables. Historical rows below are not retroactively rewritten.

Phase 1 closeout evidence recorded 2026-12-23 on branch `phase1/infrastructure-consolidation` (uncommitted candidate on `26798cb`). This register records only what was actually executed or observed. Historical evidence recorded before this closeout is labelled as historical and was not re-executed. Detailed generated matrix: [phase1-acceptance-report.md](../implementation/phase1-acceptance-report.md). Narrative: [phase1-closeout-results.md](../implementation/phase1-closeout-results.md). The [independent review](../implementation/phase1-independent-review.md) records later audit corrections (including `proinspect_connect` candidate inclusion and the 8-test phase1 suite); the generated acceptance report and historical closeout files are preserved as the earlier snapshot, not retroactively rewritten as runtime acceptance.

## Evidence status legend

`Implemented` = code/config exists and was reviewed locally; `Statically validated` = local static/unit checks executed; `Runtime-tested` = local runtime process exercised; `Externally validated` = previously recorded external verification, not repeated here; `Blocked` = required execution not performed; `N/A` = out of scope for provider-free Phase 1.

## Executed local commands and observed outcomes

| Command | Observed outcome |
| --- | --- |
| `npm ci --no-audit --no-fund` | Installed 73 locked packages after syncing `package-lock.json` for new workspace packages `@proinspect/api-foundation` and `@proinspect/storage`; Node 24.14.1 emitted expected `EBADENGINE` warning (target Node 22). |
| `env PROINSPECT_D1_DATABASE_ID=00000000-0000-4000-8000-000000000001 PROINSPECT_D1_DATABASE_NAME=build-check-only PROINSPECT_R2_BUCKET_NAME=build-check-only CI=true npm run build` | Passed: Core Worker built via Vite/cf with synthetic non-secret values (bundle ~0.84 kB). No deploy/dry-run dispatch. |
| `npm test` | 36 tests, 36 pass, 0 fail, 0 skipped (Node v24.14.1; target Node 22 per `.node-version`) |
| `npm run build:apps` | Built 8 static shells and manifest checksums under ignored `dist/apps/`; all `enabled: false` |
| `python3 infrastructure/frappe/lock.py audit` | Passed; audited Frappe, ERPNext, HRMS, CRM, Telephony, Helpdesk, Insights pins, `frappe_docker` pin, base image digests, Python lock constraints |
| `python3 infrastructure/frappe/test_phase1.py` | 8 tests, OK (re-run after independent review generalized manifest checks) |
| `python3 -m unittest discover -s services/frappe/proinspect_connect/tests -p 'test_*.py'` | 12 tests, OK, no Frappe site required |
| `python3 infrastructure/runtime/scripts/validate-pins.py` | Passed: runtime pins, profiles, realm and secret placeholders valid |
| `python3 infrastructure/runtime/scripts/validate-compose.py` | Passed: runtime, tunnel, identity and signing Compose profile combinations validate with a synthetic temporary environment (never reads private `.env`) |
| `python3 -m compileall -q infrastructure/frappe infrastructure/runtime/scripts services/frappe/proinspect_connect` | Passed (no compile errors) |
| `bash -n infrastructure/runtime/scripts/*.sh` and `sh -n infrastructure/runtime/database/postgres-init.sh` | Passed |
| `shellcheck -x infrastructure/runtime/scripts/*.sh` | Exit 0 after authored fixes |
| `actionlint -shellcheck=` | Exit 0 across workflows |
| `sqlite3 :memory: '.read database/migrations/0001_platform_foundation.sql'` | Applied cleanly to disposable in-memory SQLite; technical tables only; feature flags default 0 |
| `git diff --check` | Exit 0 |
| Targeted secret-marker scan (`git grep --untracked` for private-key headers, GitHub PAT prefixes, tunnel-token prefix, excluding test/doc fixtures) | No matches outside intended test/example patterns; targeted scan only, not a claim of exhaustive secret scanning |
| Read-only `docker info --format '{{.OSType}}|{{.Architecture}}|{{.NCPU}}|{{.MemTotal}}'` | `linux|aarch64|4|4107075584` (~3.83 GiB Docker memory, below 6 GiB gate) |
| `bash infrastructure/runtime/scripts/capacity.sh --require` (read-only probe) | Exit 1: Docker `linux`, 4 CPUs, 3916 MiB (~3.83 GiB) memory below 6 GiB minimum; host disk ~5.4–5.7 GiB free at 98% used across closeout probes (final generated report records its read) below 12 GiB minimum |
| `node scripts/phase1-acceptance.mjs --write` | Generated 32 checks with **16 Statically validated, 12 Blocked, 1 Implemented, 1 Runtime-tested, 1 Externally validated, 1 N/A** |

## 32-check evidence matrix

| ID | Check | Status | Evidence / gap |
| --- | --- | --- | --- |
| A1 | Historical verified baseline preserved | Statically validated | `git diff --quiet HEAD -- infrastructure/frappe/verified-build.json` passed; digest `sha256:5e0430...774c`, commit `b596cff...4e05`, run `51263508606` unchanged |
| A2 | Exact source/Python locks audited | Statically validated | `lock.py audit` passed; 8 offline phase1 tests passed; JSON manifests parsed |
| A3 | Runtime pins, profiles, secret placeholders | Statically validated | `validate-pins.py` passed for 7 image pins; shell syntax and compileall passed |
| A4 | Release workflow channel controls | Statically validated | `npm test` (including release-controls tests) and `actionlint` passed; no workflow dispatch |
| A5 | GitHub protected environments | Blocked | `frappe-accepted` / `frappe-approved` settings external; not verified/configured |
| A6 | ARM64 candidate build and immutable publication | Blocked | No build, dispatch, GHCR push or remote action performed |
| B1 | Flow supervisor, procps, socket, callback/Redis config | Statically validated | 8 phase1 tests; Compose validation; ShellCheck pass; live runtime not exercised |
| B2 | Candidate Flow runtime acceptance | Blocked | Requires accepted ARM64 image and disposable site run |
| B3 | Paid model-provider Flow execution | N/A | Requires provider credentials/test data; out of scope for provider-free smoke acceptance |
| C1 | Keycloak PostgreSQL service/role/opt-in profile | Statically validated | Pinned Keycloak 26.8.4 digest profile validates; `postgres-init.sh` creates isolated DB/role; no published port |
| C2 | Realm and OIDC client least privilege | Statically validated | `validate-pins.py` realm checks: registration off, web client public PKCE S256 auth-code only, 8 test redirect hosts, no committed secret |
| C3 | Keycloak runtime discovery/token/privilege tests | Blocked | Identity profile not started; setup/test scripts not executed; no runtime credentials |
| C4 | Native Frappe Keycloak Social Login Key config | Implemented | `setup/sso.py` + `configure-frappe-sso.sh` authored with `sign_ups=Deny` and stdin secret; not applied to any site |
| D1 | Documenso PostgreSQL/profile/cert mount | Statically validated | Pinned v2.23.1 digest profile validates; dedicated DB/role; read-only `.local/documenso-keys` mount; signup disabled; no published port |
| D2 | Documenso webhook verification adapters | Statically validated | JS integration tests and Python custom app tests verify v1 secret/v2 HMAC, unknown event ignore, no raw payload persistence |
| D3 | Documenso runtime/cert/signing lifecycle | Blocked | Profile not started; no certificate/admin/API token/webhook/signing test executed |
| E1 | ProInspect Connect technical foundation | Statically validated | 12 offline Python tests passed; technical DocTypes/endpoints/adapters/logic; feature flags default false |
| E2 | Custom app image inclusion/site install/runtime checks | Blocked | `proinspect_connect` included in candidate build inputs via `sources.lock.json` `localApps`, Containerfile copy/editable install/verify/build, workflow context copy/`verify-image`, and generalized full-set acceptance; no candidate image built/published and no site installed/runtime-tested |
| F1 | Eight disabled application shells and builds | Statically validated | 8 apps + 4 services = 12 unique test hosts; all `enabled: false`; deterministic `build:apps` output with checksums |
| F2 | Local preview HTTP runtime routes | Runtime-tested | `foundation.test.mjs` started loopback preview server and checked health, applications, 8 shell routes, 404/405 |
| F3 | Browser rendering, real auth, business UI | Blocked | Shells disabled/empty; no browser E2E; ADR-011 proposed; no business requirements |
| G1 | Private R2-compatible object storage interface | Statically validated | `storage.test.mjs` passed key traversal, checksum/size/no-overwrite/delete confirmation/no public URL or credential surface |
| G2 | D1 technical migration | Verified 2026-12-23 | Statically validated and applied to the development D1 after a schema checkpoint (no application data existed); tables, indexes and migration record verified; new tables empty |
| G3 | Existing Cloudflare D1/R2 bindings | Externally validated | Historical repository evidence 2026-12-22 records provisioned/bound resources; not re-verified or mutated here |
| G4 | Live Cloudflare/DNS/tunnel/independent backup cutover | Blocked | Prohibited/unavailable: canonical domain, provider selection, tunnel token, live DNS/tunnel mutation, independent backup verification |
| H1 | Secret hygiene, redaction, diff hygiene | Statically validated | Targeted marker scan clean; `git diff --check` passed; contract/redaction tests passed |
| H2 | Backup manifest/checksum/restore tooling | Statically validated | Synthetic manifest verify + tamper detection via `restore-check.sh --local`; restore-drill restricts disposable DBs; live execution not performed |
| H3 | Host capacity and live backup/restore prerequisite | Blocked | Measured Docker 3.83 GiB RAM (<6), host disk ~5.4–5.7 GiB free at 98% (<12); existing stack not backed up or drilled |
| H4 | Independent encrypted R2 restic/D1/document backup | Blocked | Requires restic/rclone/R2/D1 credentials, independent destination and sign-off; not provided |
| I1 | Candidate site acceptance on ARM64 runner | Blocked | Requires candidate image and `frappe_ci.py --apply` on disposable runner |
| I2 | Digest promotion and existing-site cutover | Blocked | Requires protected approval, maintenance authorization, recovery rehearsal, capacity; no deployment |
| J1 | Closeout report and 24-step deployment sequence | Statically validated | `phase1-closeout-results.md` present; `DEPLOYMENT_SEQUENCE.md` contains 24 numbered steps (Bash/commands authored, not executed) |

## Cloudflare implementation evidence (2026-12-24)

Recorded in [phase1-cloudflare-deployment-results.md](../implementation/phase1-cloudflare-deployment-results.md). Synthetic values only; no Cloudflare deployment, DNS change or GitHub protection change was executed.

| Check | Result | Evidence status |
| --- | --- | --- |
| `npm test` (Node v24.14.1; pinned Node 22 not verified locally) | 41/41 passing | Executed locally |
| `npm run build:apps`, `npm run build`, `npm run deploy:check` (synthetic variables) | Passing | Executed locally |
| Cloudflare deployment | Runs `51481479869` (`44d4885`, version `ce4affc7`) and `51482857508` (`49171e7`) succeeded; active version `715f44f6-4d16-40c9-89f6-d25bf8e61342` (deployment `eb0fe3a0…`, 2026-12-24T01:32:14Z; provenance `655f22a` via final Workers Builds run before disconnection). Workers Builds disconnected: trigger list empty, trigger deleted `2026-12-24T01:38:37Z` (OB-21 closed). | Passed (automated workflow + Cloudflare API + live checks 2026-12-24) |
| D1 export and R2 copy (OB-10) | Export sha256 `95949ad6…0e24`; R2 copy md5 verified; local SQLite restore `ok` | Passed (D1 scope; live restore not executed) |
| Deploy workflow `worker-deploy.yml` | `actionlint` passes; secret and variables set; run `51481479869` succeeded | Passed (OB-18 closed) |
| GitHub protection (OB-19) | `main` required checks and no force-push/deletion; Frappe environments created, owner reviewer, `main` only; PR approval not required (owner decision) | Applied 2026-12-23 |
| Remote Worker and hostname checks | Health/shell 200 on 12 hosts; API session 401, CORS, 404/405 and security headers verified; API, 8 application shells and 3 non-API service hostnames (404, no shell) checked by `scripts/verify-deployment.mjs`; re-verified 2026-12-24 health/features and 8 portal shells 200 | Passed |
| Expanded Frappe candidate (2026-12-24+) | Combined remote ARM64 candidate run `51519890287` (head `7525f89b21d2d7d1dc425cc3f21ce97819cc4c9e`, job `159220963080`, immutable tag `sha-7525f89b21d2d7d1dc425cc3f21ce97819cc4c9e`, digest `sha256:6417bb4d4d2962cfb7274db867b3ee5fea444024c5cdb84e8a9286113e4ed70c`, tested image `sha256:30e470ef13795aef287af0f8db1a0123597d74c1ffffd47d5f0446062136d44f`, artifact `17743698037`); combined candidate installed and verified the expanded applications (Wiki, Payments, Learning, AU Localisation, Builder) plus the AU localisation patch; expanded application acceptance (Image build, Clean site installation, Migration, Frontend assets, Routes, Permission checks, Data isolation, Functional smoke tests, API integration tested, Existing regression tests, Backup and restore, Candidate publication, Dependency lock, Documentation) recorded in [APPLICATION_ACCEPTANCE_REGISTER.md](APPLICATION_ACCEPTANCE_REGISTER.md) | See [APPLICATION_ACCEPTANCE_REGISTER.md](APPLICATION_ACCEPTANCE_REGISTER.md) and [phase1-application-expansion-results.md](../implementation/phase1-application-expansion-results.md) |

## Historical baseline evidence (from input/record, not re-executed here)

- `verified-build.json`: historical image compilation/publication/local download/application installation/Helpdesk defaults/database migration/workers/HTTP API/site backup/infrastructure backup recorded passed in workflow run `51263508606`; Flow server marked `requires_review`; browser functional tests, backup restoration test and production readiness marked pending.
- Installed historical versions observed: Frappe 16.68.0, ERPNext 16.64.0, HRMS 16.61.0, CRM 16.10.0, Helpdesk 16.3.0, Insights 3.52.2, Telephony 0.0.1, Flow 0.1.31.
- Existing runtime resources preserved untouched: containers `proinspect-frappe`, `proinspect-runtime`; network `proinspect-runtime-frappe`; volume `proinspect-frappe_sites`; site `test-frappe.proinspect.systems`; local `127.0.0.1:8081 → 8080`.
- Cloudflare provisioning evidence dated 2026-12-22 described in [ENVIRONMENT_REGISTER.md](ENVIRONMENT_REGISTER.md) and `infrastructure/cloudflare/`; not re-verified in this closeout.

## Explicitly not executed

Remaining items not executed: workflow dispatch; GitHub environment setup; Keycloak/Documenso runtime startup or fixture provisioning; live backup/restore/restore drill; restic/rclone/D1 export; `16-dev` promotion; live Cloudflare/DNS/tunnel/Worker deployment; existing-site cutover; browser E2E; real authentication; any business workflow; paid services; Doc Intelligence/DocStudio operational scope (image build, clean site installation, migration, frontend assets, routes, permission checks, data isolation, functional smoke tests, API integration, existing regression tests, backup and restore, candidate publication, documentation). Remote ARM64 image build/publication and disposable site acceptance for the expanded applications (run `51519890287`) were executed; Doc Intelligence/DocStudio excluded.

## Evidence handling rules

- Store future evidence in this register and the acceptance report with commit/run/digest, date, operator and exact command output summary; keep credentials/private logs outside Git.
- Do not mark `Blocked` as `Statically validated` merely because code exists.
- The historical `verified-build.json` is immutable evidence of the historical image and must never be repurposed for a candidate build.

## Corrective evidence superseding older blocked candidate entries — 25 December 2026

[Run 51741970723](https://github.com/info-rbp/ProInspect-Property-Platform/actions/runs/51741970723), job `159954738531`, source `f4054f1bfd6756128c3db4f6839ff41bc31ea534`, registry digest `sha256:53fcbd8a02411c176959fc68f3bb27491e9b980106dc2ddfd9dcae1b05e0d798`. All 15 installed; verified targeted Wiki/Connect, Payments, Learning, Builder, DocStudio, Doc Intelligence quarantine and AU localisation checks, shared migration/restart/backup/restore and snapshot checksum. Candidate digest artifact 17834295184. Both booking jobs in 51731802738 passed isolated targeted tests. Main Foundation 51741970572, Worker 51741970627 and prior unchanged runtime 51733095271 passed. Exact evidence and residual scope: [corrective closeout](../implementation/phase1-corrective-closeout.md). The earlier matrix and not-executed paragraph are historical; they do not establish current candidate failure or acceptance of any broader app-specific test. Protected acceptance/promotion, persistent deployment and live services were not executed.
