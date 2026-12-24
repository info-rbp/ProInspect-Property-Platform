# Cloudflare deployment — development Worker

This runbook covers the single development Worker. It records the existing deployment path and its preconditions. It does not claim a deployment has happened; the outcome is recorded in [phase1-cloudflare-deployment-results.md](../implementation/phase1-cloudflare-deployment-results.md).

## Scope

- One Worker: `proinspect-property-platform`.
- Bindings: D1 `DB` and R2 `DOCUMENTS`, both dedicated to development.
- No new Workers, D1 databases, R2 buckets, tunnels, Workers Paid, Containers or hosting purchases.
- No live DNS change to existing hostnames. No existing resource is deleted or overwritten.

## Preconditions

1. Node version matching `package.json` (`>=22.19.0 <23`). Local v24 passes the checks but is not the engine pin.
2. Cloudflare authentication for the deploying operator, either:
   - `node_modules/.bin/cf auth login` (interactive; check with `cf auth whoami`), or
   - a scoped `CLOUDFLARE_API_TOKEN` supplied through the protected environment. Never commit it or print it.
3. Real resource identifiers supplied through the environment, never committed:
   - `PROINSPECT_D1_DATABASE_ID`
   - `PROINSPECT_D1_DATABASE_NAME`
   - `PROINSPECT_R2_BUCKET_NAME`
4. Latest `main` (or the reviewed PR head) checked out cleanly.

## Verified local gates

Run from the repository root:

```sh
npm ci
npm test
npm run build:apps
PROINSPECT_D1_DATABASE_ID=<id> PROINSPECT_D1_DATABASE_NAME=<name> PROINSPECT_R2_BUCKET_NAME=<bucket> npm run build
PROINSPECT_D1_DATABASE_ID=<id> PROINSPECT_D1_DATABASE_NAME=<name> PROINSPECT_R2_BUCKET_NAME=<bucket> npm run deploy:check
```

`npm run build` and `npm run deploy:check` refuse to run without the three resource values; they do not fall back to placeholders. For local checks only, synthetic values such as `00000000-0000-4000-8000-000000000001` and `build-check-only` are acceptable. They must not be used against a real account.

## Deploy

```sh
npm run deploy   # cf deploy --prebuilt --no-provision (manual fallback; normal path is the worker-deploy.yml workflow on main)
```

`--no-provision` prevents the tool from creating resources. The Worker is uploaded only if the bindings already exist.

### Existing Worker conflict

`infrastructure/cloudflare/DEPLOYMENT.md` documents a force flag for a Worker whose settings are managed by the API. Use it only after confirming the target is the intended `proinspect-property-platform` Worker and the bindings match `core/cloudflare.config.ts`. Do not use it against any other Worker.

## Verification after deploy

```sh
curl -sSf https://test-api.proinspect.systems/api/v1/health
curl -sSf https://test-api.proinspect.systems/api/v1/features
curl -sSI https://test.proinspect.systems/
```

Expected: health succeeds; all feature flags are `false`; security headers are present. Record the actual output in the results document. Do not record secrets.

## Rollback

Cloudflare keeps previous Worker versions. Roll back via the dashboard, or with the `cf` CLI (discover the command with `cf cli search`), to the last known-good version. Do not delete the Worker, D1 database or R2 bucket to roll back.

## Automated builds

Automated deployment is `.github/workflows/worker-deploy.yml`: it runs on `main` in the protected `cloudflare-development` environment, with a concurrency guard, the test/build/deploy:check steps, `--no-provision`, and live health, features and header checks. The environment secret `CLOUDFLARE_API_TOKEN` is set (scoped: Workers Scripts edit; D1 edit on `proinspect-property-platform-db`; R2 read on `proinspect-property-platform-private`). Post-deploy, `scripts/verify-deployment.mjs` runs read-only live checks. The owner-actioned Workers Builds disconnection was verified 2026-12-24 (trigger list empty; trigger `35c72e7e-76bf-43bc-be63-ec3be40f9e9e` deleted `2026-12-24T01:38:37Z`); GitHub Actions is the single automated path and OB-21 is closed. Evidence: [phase1-cloudflare-deployment-results.md](../implementation/phase1-cloudflare-deployment-results.md).

## Live state (verified 2026-12-24)

- Worker version `715f44f6-4d16-40c9-89f6-d25bf8e61342` at 100% (deployment `eb0fe3a0…`, `2026-12-24T01:32:14Z`); bindings D1 `DB` → `149b8dc1-67d7-4fba-8cdd-a4c5cbb702a8` and R2 `DOCUMENTS` → `proinspect-property-platform-private` intact; twelve custom domains enabled.
- `/api/v1/health` and `/api/v1/features` verified live; all flags remain `false`; eight portal shells return 200.
- Local `cf` CLI remains unauthenticated; deployment uses the GitHub Actions environment secret.

## Blocked until an operator supplies access

- Local `cf` CLI login/API token for manual fallback (workflow deployment path is operational).
- Persistent backend/tunnel routing to Keycloak/Frappe/Documenso origins (OB-11). DNS/tunnel must not be changed without approval.
