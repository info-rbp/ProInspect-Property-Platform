# Phase 1 Cloudflare deployment results

Status: **Cloudflare Worker foundation operational; GitHub Actions is the sole automated deployment path; owner-actioned Workers Builds disconnection verified (OB-21 closed). D1/R2 bindings and all twelve test hostnames verified. Frappe promotion to `16-dev` was not executed (OB-20).**

Evidence dates: 2026-12-23 to 2026-12-24 (UTC). Reconciled 2026-12-24 against `main` `655f22aa8c9bcd59b6ea27ee2203c156d3978ec7`. No secrets, token values or customer data are recorded here.

## Active Worker and deployment provenance (2026-12-24)

| Item | Verified value |
| --- | --- |
| Worker | `proinspect-property-platform` (single environment; account `8ca23ac6d2cc906d4dd13b8da5ea2b25`) |
| Active version | `715f44f6-4d16-40c9-89f6-d25bf8e61342` (100% traffic) |
| Active deployment | `eb0fe3a0-3ebe-4cd5-9b6f-8072fcf72d80`, created `2026-12-24T01:32:14Z`, source `cf_cli`, author `info@remotebusinesspartner.com.au` |
| Version creation | `2026-12-24T01:32:13Z`, source `cf_cli`, `workers/triggered_by = version_upload`; script etag `ecee5bf411ec55e281ed0d1716044becb458a4b7c85ee59d087c495fd2e439ae` |
| Deployed commit provenance | Last Workers Builds check on `655f22a` (build `9b690ebb-1d9c-47d4-84fc-9f86c89164a7`) ran 01:31:40–01:32:22Z (success); its uploaded version became active at 01:32:13–14Z. `655f22a` differs from prior deploy commit `49171e7` only by docs (`docs/implementation/phase1-cloudflare-deployment-results.md`), so Worker code is unchanged. Cloudflare deployment/version metadata does not carry a Git SHA annotation; provenance is established by GitHub check-run/build timing and the immutable commit diff, not by deployment tags alone. |
| Bindings | D1 `DB` → `149b8dc1-67d7-4fba-8cdd-a4c5cbb702a8` (`proinspect-property-platform-db`); R2 `DOCUMENTS` → `proinspect-property-platform-private` — verified on active version |
| Custom domains | 12 enabled custom domains (8 portal hosts + API + identity/frappe/signatures placeholders), unchanged |
| Live check 2026-12-24 | `https://test-api.proinspect.systems/api/v1/health` → 200 `service=proinspect-core-api`, `businessFeaturesEnabled=false`, `authentication=not-configured`; `/api/v1/features` → 200 all flags false; eight portal hosts return HTTP 200 shells |
| Deploy mechanism | `.github/workflows/worker-deploy.yml` (main only; protected `cloudflare-development`; `--no-provision`; concurrency `worker-deploy-development`; token limited to gate/deploy steps) |
| Last GitHub Actions deployment | Run `51482857508` (push, merge commit `49171e7`) succeeded 01:29:38–01:30:19Z; earlier manual run `51481479869` on `44d4885` created version `ce4affc7-d86e-41fc-b039-cc5b115346a4`. Active version was subsequently replaced by the final Workers Builds run before disconnection. |

## Workers Builds disconnection (OB-21) — verified

Cloudflare API evidence captured 2026-12-24:

- `GET /accounts/8ca23ac6d2cc906d4dd13b8da5ea2b25/builds/workers/proinspect-property-platform/triggers` returns an empty list `[]`.
- Build `9b690ebb-1d9c-47d4-84fc-9f86c89164a7` references trigger `35c72e7e-76bf-43bc-be63-ec3be40f9e9e` ("proinspect-platform build token") with `deleted_on = 2026-12-24T01:38:37.148Z`, `status = stopped`, `build_outcome = success`. Trigger configuration had `branch_includes=["main"]`, `path_includes=["*"]`, build command `npm test && npm run build && npm run deploy:check`, deploy command `npm run deploy`.
- The last Workers Builds check-run on `main` (`655f22a`) started `2026-12-24T01:31:48Z` and completed `01:32:23Z` (success); no later Workers Builds check exists. The trigger was deleted at `01:38:37Z` after that build.
- No replacement Cloudflare resources were created; the Worker, D1, R2 buckets, custom domains and DNS were not modified by this work.
- Future commits on `main` will not trigger Workers Builds; GitHub Actions remains the single automated path. Verifier improvement work will record active-version/commit provenance where the Cloudflare API supports it.

## Completed and verified

| Item | Evidence |
| --- | --- |
| Worker API and eight disabled app shells | PRs #2–#14 merged. `npm test` 41/41 pass on `655f22a`; foundation and worker-build checks green. Shells intentionally disabled; no business features. |
| Cloudflare account authentication (Plugin) | Authenticated as operator account; account `8ca23ac6d2cc906d4dd13b8da5ea2b25`. |
| API behaviour | Health/features/integrations return expected 200; `/api/v1/session` returns 401 `UNAUTHENTICATED` unauthenticated; unknown route 404; POST to health 405; CORS restricted to registered app origins; pending routes fail closed; security headers HSTS/XFO/nosniff/CSP present. |
| Hostnames | Twelve custom domains enabled; eight portal shells 200; service hostnames (identity/frappe/signatures) return 404 and no shell via registry-driven verifier; all twelve return 200 `/api/v1/health` when routed to API. |
| D1 migration `0001_platform_foundation` | Applied 2026-12-23 (creation-only, 9 statements); verified tables/indexes and empty new tables; feature flags default off. No business schema. |
| R2 `DOCUMENTS` | Private bucket; synthetic round-trip wrote, listed, read and deleted a 30-byte object; bucket empty again. |
| D1 export backup (OB-10 D1 scope) | Export 2043 bytes (sha256 `95949ad6…0e24`); private R2 backup copy md5 verified; local SQLite restore `ok` and schema validated; live D1 restore not executed. |
| Free allocations | Workers 29 scripts (limit 100); D1 10/10 databases in use; R2 27 buckets in use. No paid plan, add-on or Containers activated; no new database/bucket created. |
| GitHub protection (OB-19) | `main`: required checks `foundation`, `worker-build`; force-push/deletion disabled; environments `frappe-accepted` and `frappe-approved` each have required reviewer + branch policy; no required PR approvals (single-owner decision recorded). |
| Frappe candidate (historical) | Run `51368081182` (`efa21af`) succeeded with ARM64 build, disposable acceptance and immutable publication `sha-efa21af42bc046364bca6107866f27cbb35bf2e0` digest `sha256:2e9511aaefcba882118590bb29039d0427a679402805c97452e9f3e8ab6527f9`. Not promoted to `16-dev`. |

## Historical evidence retained

- 2026-12-23 deployment of version `e841f061` (commit `b1cc833`), and manual workflow run `51481479869` (`44d4885`, version `ce4affc7`).
- Merge-triggered run `51482857508` (`49171e7`) deployed version `b1dab9b4-e719-4f23-b4eb-d6ebba65c486` (and adjacent deployment/version records) before the final Workers Builds run on `655f22a` replaced it. These remain historical records; they are not the currently serving version.

## Open items

| ID | Status | Needed to close |
| --- | --- | --- |
| OB-20 | Deferred (owner approval) | Owner approval before any Frappe promotion to `16-dev`; candidate `accept`/`approve` jobs remain separate protected actions. |
| OB-11 | Open (persistent backend routing) | Domain/provider decision, tunnel/backend routing to persistent Frappe/Keycloak/Documenso origins, HTTPS origin verification. Cloudflare host routing itself is verified. |
| OB-24/OB-34 etc. | See [Open Blockers Register](../registers/OPEN_BLOCKERS_REGISTER.md) | Application expansion and backup/runtime blockers. |

## Next steps

1. Deploy the verifier improvement through `.github/workflows/worker-deploy.yml` on the next relevant `main` merge and verify active deployment provenance where supported.
2. Preserve Cloudflare resources and keep Workers Builds disconnected (OB-21 closed).
3. Owner approval remains required for Frappe `16-dev` promotion and persistent backend hosting/routing.
