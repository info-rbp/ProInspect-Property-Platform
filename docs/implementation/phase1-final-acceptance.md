# Phase 1 final acceptance

Evidence date: 2026-12-23 (UTC). Scope: operational close-out of the Phase 1 technical foundation on the single development environment. This record does **not** claim business-feature acceptance, Frappe promotion or existing-site cutover. No secret values, tokens or customer data are recorded here.

## Accepted scope

| Item | Evidence |
| --- | --- |
| Core API Worker `proinspect-property-platform` | Live (version `e841f061`). `/api/v1/health` returns `ok`; `/api/v1/features` returns `businessFeatures`, `documentStorage`, `integrationWebhooks` all `false`. |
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
- **Blocked:** the environment secret `CLOUDFLARE_API_TOKEN` is not set. The job fails at its first step until it is added. The token should be scoped to Workers Scripts edit, D1 edit on `proinspect-property-platform-db`, and R2 read on `proinspect-property-platform-private`. Set it with `gh secret set CLOUDFLARE_API_TOKEN --env cloudflare-development`. The first run has not been executed, so automated deployment is not yet verified.
- The `cf` CLI login path is not used. The deployment token replaces it.

## Admin status interface

- Public availability (feature flags, integration states, authentication state) is already exposed through the shells and `/api/v1/integrations` and `/api/v1/features`.
- A protected admin status page is **blocked**. The `admin-portal` is `staff` access, and no identity provider is configured (Keycloak is not running). The code fails closed and must not show status content without authentication. The page should be added once Keycloak authentication is verified (OB-04).

## Decisions

- **OB-19 (single-owner model):** required status checks are retained. Required PR approval is not enabled, because the sole operator cannot approve their own PRs and it would block merges. Not represented as a passed second-person review.
- **OB-20 (Frappe promotion):** the candidate `sha-efa21af42bc046364bca6107866f27cbb35bf2e0` is not promoted to `16-dev`. Promotion needs separate explicit owner approval. No repeat candidate build was started.
- Merges to `main` still trigger the Frappe candidate job, which publishes only an immutable `sha-<commit>` tag.

## Remaining blockers

| ID | Status |
| --- | --- |
| CLOUDFLARE_API_TOKEN environment secret (OB-18) | Blocked until the owner adds it. |
| Protected admin status page (OB-04) | Blocked until Keycloak authentication is verified. |
| Promotion of the Frappe candidate to `16-dev` (OB-20, OB-08) | Deferred pending owner approval. |
| Frappe runtime and site acceptance (OB-02, OB-03, OB-05 to OB-09) | Open; out of scope for this close-out. |

## Not executed

Frappe image build or recompile; `16-dev` promotion; existing-site cutover; live D1 restore; Workers Paid or Containers activation; any paid purchase; DNS change; repository visibility change.
