# Phase 1 final acceptance

**Updated owner direction (25 December):** [revised scope](phase1-owner-revised-scope.md) approves four additional app installations; comprehensive workflow testing deferred to dedicated stage and persistent hosting remains deferred. The revised disposable installation evidence is now verified; protected release remains separate.

Evidence date: 2026-12-23 (UTC); **reconciled/reissued 2026-12-25** with expanded Phase 1 application evidence. Scope: operational close-out of the Phase 1 technical foundation on the single development environment. This record does **not** claim business-feature acceptance, Frappe promotion or existing-site cutover. Expanded applications are recorded in [phase1-application-expansion-results.md](phase1-application-expansion-results.md). No secret values, tokens or customer data are recorded here.

## Accepted scope

| Item | Evidence |
| --- | --- |
| Core API Worker `proinspect-property-platform` | Live at version `715f44f6-4d16-40c9-89f6-d25bf8e61342` (active deployment `eb0fe3a0…`, `2026-12-24T01:32:14Z`, source commit `655f22a`). `/api/v1/health` returns `ok`; `/api/v1/features` returns `businessFeatures`, `documentStorage`, `integrationWebhooks` all `false` (verified live 2026-12-24). Historical versions `e841f061`/`ce4affc7`/`b1dab9b4` retained as history. |
| Eight disabled application shells | Shells served on the registered hostnames; no business features enabled. |
| Hostnames | Twelve development hostnames serve the expected shell or health response (see [phase1-cloudflare-deployment-results.md](phase1-cloudflare-deployment-results.md)). |
| D1 foundation | Migration `0001_platform_foundation` applied; schema matches `database/migrations/0001_platform_foundation.sql`. |
| R2 documents bucket | Bound as `DOCUMENTS` to `proinspect-property-platform-private`. Synthetic round-trip passed. |
| Automated tests | `npm test` 41/41 pass on `main` (`0a6f316`). CI required checks `foundation` and `worker-build` green. |
| Branch protection | `main`: required checks `foundation`, `worker-build`; force-push and deletion disabled. Single-owner model: PR approval is not required (see Decisions). |

## Backup and restore (OB-10)

| Step | Result |
| --- | --- |
| D1 export (two-step polling with `current_bookmark`) | Completed. 2043 bytes. sha256 `95949ad6…0e24`; md5 `63a9a730…`. |
| Local SQLite restore | Integrity check `ok`; restored schema matches the migration file. |
| Independent copy | Uploaded to R2 bucket `proinspect-property-platform-backups` at `d1/proinspect-property-platform-db/phase1-final-20261223T163845Z.sql`. Object md5 matches the export. |
| Manifest | Local manifest at `infrastructure/runtime/.local/backups/d1-phase1-final/manifest.json` (gitignored). |

Restore was verified only in local SQLite and CI. A restore into the live D1 database was not performed, to avoid overwriting records.

## Automated deployment (OB-18)

- Workflow `.github/workflows/worker-deploy.yml` is the single automated deployment mechanism. It runs on `main` for deployable changes or manually. It runs `npm test`, the builds, `deploy:check`, `npm run deploy` with `--no-provision`, and live health, features and security-header checks.
- It uses the protected GitHub environment `cloudflare-development` (branch policy `main`). Variables are set: `CLOUDFLARE_ACCOUNT_ID`, `PROINSPECT_D1_DATABASE_ID`, `PROINSPECT_D1_DATABASE_NAME`, `PROINSPECT_R2_BUCKET_NAME`. The live `DOCUMENTS` binding was confirmed to use `proinspect-property-platform-private`.
- `actionlint` passes on all workflows.
- **Verified:** environment secret `CLOUDFLARE_API_TOKEN` is set (scoped to Workers Scripts edit, D1 edit on `proinspect-property-platform-db`, R2 on `proinspect-property-platform-private`). Deploy runs `51481479869` (`44d4885`, version `ce4affc7`) and `51482857508` (`49171e7`) succeeded. `scripts/verify-deployment.mjs` (read-only, registry-driven) passed live. No D1 or R2 resource was created.
- **Closed (OB-21):** Workers Builds disconnection was verified via Cloudflare API on 2026-12-24: the workers build trigger list is empty, trigger `35c72e7e-76bf-43bc-be63-ec3be40f9e9e` has `deleted_on = 2026-12-24T01:38:37.148Z`, and the last Workers Build (`9b690ebb-…`) completed at 01:32:22Z on `655f22a` before disconnection. Active version `715f44f6-4d16-40c9-89f6-d25bf8e61342` was created by that final Workers Build (01:32:13Z; deployment 01:32:14Z); D1/R2 bindings remain intact. GitHub Actions is now the sole automated deployment path. See [Cloudflare deployment results](phase1-cloudflare-deployment-results.md).
- The `cf` CLI login path is not used locally. The deployment token replaces it.

## Admin status interface

- Public availability (feature flags, integration states, authentication state) is already exposed through the shells and `/api/v1/integrations` and `/api/v1/features`.
- A protected admin status page is **blocked**. The `admin-portal` is `staff` access, and no identity provider is configured (Keycloak is not running). The code fails closed and must not show status content without authentication. The page should be added once Keycloak authentication is verified (OB-04).

## Decisions

- **OB-19 (single-owner model):** required status checks are retained. Required PR approval is not enabled, because the sole operator cannot approve their own PRs and it would block merges. Not represented as a passed second-person review.
- **OB-20 (Frappe promotion):** the candidate `sha-efa21af42bc046364bca6107866f27cbb35bf2e0` is not promoted to `16-dev`. Promotion needs separate explicit owner approval. New expanded image verified in run 51741970723; historical digests retained.
- Merges to `main` still trigger the Frappe candidate job, which publishes only an immutable `sha-<commit>` tag.

## Remaining blockers

| ID | Status |
| --- | --- |
| Workers Builds Git connection (OB-21) | Closed 2026-12-24: Cloudflare API verified trigger deletion (`01:38:37Z`) and empty trigger list. |
| Protected admin status page (OB-04) | Blocked until Keycloak authentication is verified. |
| Promotion of the Frappe candidate to `16-dev` (OB-20, OB-08) | Deferred pending owner approval. |
| Expanded approved application candidate acceptance (OB-22) | [Run 51741970723](https://github.com/info-rbp/ProInspect-Property-Platform/actions/runs/51741970723), job `159954738531`, source `f4054f1bfd6756128c3db4f6839ff41bc31ea534`, registry digest `sha256:53fcbd8a02411c176959fc68f3bb27491e9b980106dc2ddfd9dcae1b05e0d798`; 15 apps installed, scoped targeted tests, restore and immutable publication passed. Broader application-specific requirements and protected/persistent acceptance remain open. |
| Persistent Frappe runtime/hosting, Keycloak, Documenso (OB-03, OB-04, OB-05, OB-08, OB-11, OB-17) | Open/deferred; disposable CI acceptance does not establish persistent availability. |
| Application-specific blockers (OB-23 to OB-34) | See [OPEN_BLOCKERS_REGISTER.md](../registers/OPEN_BLOCKERS_REGISTER.md). |

## Not executed

Protected Frappe acceptance and `16-dev` promotion; existing-site cutover; live D1 restore; Workers Paid or Containers activation; any paid purchase; DNS change; repository visibility change.

## Final determination — 25 December 2026

All 18 intended shared apps are included in a successfully published candidate; Suite and supporting Mailroom installed independently. See [owner-revised installation closeout](phase1-revised-installation-closeout.md). See [corrective closeout](phase1-corrective-closeout.md) and [Wiki readiness](wiki-readiness-report.md). This is technical candidate acceptance evidence, not formal owner sign-off of Phase 1, and not persistent deployment. Owner resolved document governance, identifiers, intended software licence acceptance and adoption. Remaining decisions: hosting, business and provider boundaries, protected release, operational recovery and monitoring. Phase 2 business documentation may proceed in Google Drive concurrently. Do not migrate approved business content or promote a runtime until the relevant gates are explicitly satisfied or deferred.
