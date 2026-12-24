# Phase 1 Cloudflare deployment results

Status: **Cloudflare Worker deployed through the GitHub Actions workflow (run `51481479869`, commit `44d4885`) and verified live. D1 migration applied; R2 binding verified; GitHub protections applied (OB-19 closed by decision). Workers Builds still connected (OB-21, owner action). Frappe promotion to `16-dev` was not executed (OB-20).**

Evidence dates: 2026-12-23 to 2026-12-24 (UTC). Repository `main` at `44d4885`. No secrets, token values or customer data are recorded here.

## Completed and verified

| Item | Evidence |
| --- | --- |
| Worker API and eight disabled app shells | PRs #2 to #9 merged. `npm test` 41/41 pass. Worker source unchanged since `b1cc833`, so the deployed code matches `main`. |
| Cloudflare authentication (Plugin) | Authenticated as the operator account; account `8ca23ac6d2cc906d4dd13b8da5ea2b25`. |
| Worker | `proinspect-property-platform` live at version `b1dab9b4-e719-4f23-b4eb-d6ebba65c486` (run `51482857508`, merge commit `49171e7`, post-deploy verifier passed); earlier version `e841f061` (deployed 2026-12-23T16:11:08Z, 100% traffic). |
| Bindings | D1 `DB` to `proinspect-property-platform-db`; R2 `DOCUMENTS` to `proinspect-property-platform-private`. |
| Hostnames | Twelve custom domains enabled. Eight portal hosts return the HTML shell (200). `/api/v1/health` returns 200 on all twelve hosts. |
| API behaviour (`test-api`) | Health, features and integrations return 200. `/api/v1/session` returns 401 without a token and with an invalid bearer. Unknown route returns 404. `POST` to health returns 405. CORS allows only the app origin; a foreign origin receives no `Access-Control-Allow-Origin`. Security headers present. |
| D1 pre-migration checkpoint | The database held only the Cloudflare-managed `_cf_KV` table (auth-protected, not readable). No application tables or rows existed, so there was no application data to overwrite. |
| D1 migration `0001_platform_foundation` | Applied (9 statements, creation-only, `IF NOT EXISTS`). Verified tables: `schema_migrations`, `platform_object_references`, `audit_events`, `idempotency_records`, `feature_flags`; indexes present; `schema_migrations` records `0001_platform_foundation`; all new tables hold 0 rows; feature flags table is empty and the code defaults flags to off. The DDL applied matches `database/migrations/0001_platform_foundation.sql`. |
| R2 `DOCUMENTS` synthetic test | Bucket was empty. A synthetic 30-byte object (`synthetic/phase1-verification.txt`) was written, listed, read and deleted; the bucket is empty again. No document data was written. |
| Free allocations | Workers: 29 scripts (Free limit 100). D1: 10 of 10 databases in use, so no new database can be created on Free; none was created. R2: 27 buckets in use, with no new bucket created. No paid plan or add-on was activated. |
| Git integration (OB-21) | **Not clean.** A Workers Builds check run succeeded on `44d4885` (version `4c6cf44d-9f2b-4027-b12b-3defc52e05d3`), so a second deploy path is still connected to `main`. Owner must disconnect it. |
| GitHub protection (OB-19) | `main`: required checks `foundation` and `worker-build`; force-push and deletion disabled. Environments `frappe-accepted` and `frappe-approved` created, owner as required reviewer, deployment limited to `main`. Required PR reviews not enabled (the sole operator cannot self-approve). Verified via API 2026-12-23. |
| Frappe candidate | Run `51368081182` (`efa21af`) succeeded. Published `sha-efa21af42bc046364bca6107866f27cbb35bf2e0`, digest `sha256:2e9511aaefcba882118590bb29039d0427a679402805c97452e9f3e8ab6527f`. Promotion to `16-dev` skipped (protected environments absent). |

## Not completed or not verified

- **Formal D1 export backup.** Superseded: a D1 export was completed on 2026-12-23 and copied to the R2 backup bucket, with a local SQLite restore check. See [phase1-final-acceptance.md](phase1-final-acceptance.md). The live D1 restore was not executed.
- **`cf` CLI authentication.** The local shell has no Cloudflare token. Deployment runs through `.github/workflows/worker-deploy.yml` using the environment secret `CLOUDFLARE_API_TOKEN` (OB-18 closed).
- **Temporary-account deployment.** Not used and not permitted.
- **Workers Paid, Containers, paid services.** Not activated.

## Open items

| ID | Status | Needed to close |
| --- | --- | --- |
| OB-18 | Closed | Secret set; run `51481479869` succeeded; post-deploy verifier passed. |
| OB-19 | Closed (decision recorded) | Required checks, no force-push/deletion, and both Frappe environments are configured. Owner decision 2026-12-24: PR approval is not required (single-owner model). |
| OB-20 | Deferred (owner approval) | Owner approval before any promotion of the Frappe candidate to `16-dev`. Merges to `main` still trigger the candidate job (publishes only `sha-<commit>`). |
| OB-21 | Open (owner action) | Disconnect the Workers Builds Git connection in the Cloudflare dashboard; confirm no Workers Builds check runs on the next `main` merge. |
| OB-10 | Closed (D1 scope) | D1 export and R2 copy completed; restic and document-copy verification not configured. See final acceptance. |

## Next steps

1. Owner: disconnect Workers Builds for `proinspect-property-platform` (OB-21).
2. Owner: approve or defer promotion of the candidate (OB-20).
