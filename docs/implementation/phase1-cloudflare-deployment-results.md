# Phase 1 Cloudflare deployment results

Status: **Cloudflare Worker deployed and verified on the development environment; D1 technical migration applied; GitHub protections applied (OB-19 partly closed). Owner decisions remain on required reviews and promotion (OB-20).** Frappe promotion to `16-dev` was not executed.

Evidence date: 2026-12-23 (UTC). Repository `main` at `fa79b76`. No secrets, token values or customer data are recorded here.

## Completed and verified

| Item | Evidence |
| --- | --- |
| Worker API and eight disabled app shells | PRs #2 to #9 merged. `npm test` 41/41 pass. Worker source unchanged since `b1cc833`, so the deployed code matches `main`. |
| Cloudflare authentication (Plugin) | Authenticated as the operator account; account `8ca23ac6d2cc906d4dd13b8da5ea2b25`. |
| Worker | `proinspect-property-platform` live at version `e841f061` (deployed 2026-12-23T16:11:08Z, 100% traffic). |
| Bindings | D1 `DB` to `proinspect-property-platform-db`; R2 `DOCUMENTS` to `proinspect-property-platform-private`. |
| Hostnames | Twelve custom domains enabled. Eight portal hosts return the HTML shell (200). `/api/v1/health` returns 200 on all twelve hosts. |
| API behaviour (`test-api`) | Health, features and integrations return 200. `/api/v1/session` returns 401 without a token and with an invalid bearer. Unknown route returns 404. `POST` to health returns 405. CORS allows only the app origin; a foreign origin receives no `Access-Control-Allow-Origin`. Security headers present. |
| D1 pre-migration checkpoint | The database held only the Cloudflare-managed `_cf_KV` table (auth-protected, not readable). No application tables or rows existed, so there was no application data to overwrite. |
| D1 migration `0001_platform_foundation` | Applied (9 statements, creation-only, `IF NOT EXISTS`). Verified tables: `schema_migrations`, `platform_object_references`, `audit_events`, `idempotency_records`, `feature_flags`; indexes present; `schema_migrations` records `0001_platform_foundation`; all new tables hold 0 rows; feature flags table is empty and the code defaults flags to off. The DDL applied matches `database/migrations/0001_platform_foundation.sql`. |
| R2 `DOCUMENTS` synthetic test | Bucket was empty. A synthetic 30-byte object (`synthetic/phase1-verification.txt`) was written, listed, read and deleted; the bucket is empty again. No document data was written. |
| Free allocations | Workers: 29 scripts (Free limit 100). D1: 10 of 10 databases in use, so no new database can be created on Free; none was created. R2: 27 buckets in use, with no new bucket created. No paid plan or add-on was activated. |
| Git integration (OB-21 check) | No Workers Builds configuration or trigger exists (API code 12040). Version-upload trigger only. Deployments are manual; no Git-driven auto-deploy on `main`. |
| GitHub protection (OB-19) | `main`: required checks `foundation` and `worker-build`; force-push and deletion disabled. Environments `frappe-accepted` and `frappe-approved` created, owner as required reviewer, deployment limited to `main`. Required PR reviews not enabled (the sole operator cannot self-approve). Verified via API 2026-12-23. |
| Frappe candidate | Run `51368081182` (`efa21af`) succeeded. Published `sha-efa21af42bc046364bca6107866f27cbb35bf2e0`, digest `sha256:2e9511aaefcba882118590bb29039d0427a679402805c97452e9f3e8ab6527f`. Promotion to `16-dev` skipped (protected environments absent). |

## Not completed or not verified

- **Formal D1 export backup.** The D1 export endpoint returned "Not currently exporting anything" and no download URL. The pre-migration checkpoint above is a schema and row-count check, not an exported backup. OB-10 (independent backup) remains open.
- **`cf` CLI authentication.** `cf auth whoami` still reports `authenticated: false`. The deployment was performed through the authenticated Cloudflare Plugin. The `npm run deploy` runbook path with the CLI is unverified (OB-18).
- **Temporary-account deployment.** Not used and not permitted.
- **Workers Paid, Containers, paid services.** Not activated.

## Open items

| ID | Status | Needed to close |
| --- | --- | --- |
| OB-18 | Open (CLI path) | Authenticate the `cf` CLI with a least-privilege credential, or accept the Plugin path as the deployment method and update the runbook. |
| OB-19 | Partly closed | Required checks, no force-push/deletion, and both environments are configured. Owner decision open: whether to require PR approval on `main` (not enabled). |
| OB-20 | Open | Owner approval before any promotion of the Frappe candidate to `16-dev`. Merges to `main` still trigger the candidate job (publishes only `sha-<commit>`). |
| OB-21 | Checked: no auto-deploy | Git build integration is absent and deployments are manual. Keep this under review if a Workers Builds connection is added later. |
| OB-10 | Open | Obtain a D1 export backup (export token or dashboard export) before any further schema change. |

## Next steps

1. Owner: decide whether to require PR approval on `main` (OB-19).
2. Owner: decide the CLI authentication path (OB-18).
3. Owner: approve or defer promotion of the candidate (OB-20).
