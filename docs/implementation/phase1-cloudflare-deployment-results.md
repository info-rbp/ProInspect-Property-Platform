# Phase 1 Cloudflare deployment results

Status: **Cloudflare deployment not executed.** The repository work is merged and the Frappe candidate build is green. The Cloudflare Worker has not been deployed because the `cf` CLI is not authenticated (OB-18). No live hostname has been verified.

Evidence date: 2026-12-23 (local time +08:00). Repository `main` at `efa21af`.

## Completed and verified

| Item | Evidence |
| --- | --- |
| Worker API and eight disabled app shells | PR #2 merged (`0215813`). `npm test` 41/41 pass. |
| Foundation CI | `foundation` and `worker-build` checks pass on PR #8. |
| Frappe in-image fixes | PRs #3 to #8 merged (`99f8079`, `e7afe0f`, `61f87cd`, `57d870e`, `999fb65`, `efa21af`). |
| Frappe candidate build on `main` | Run `51368081182` (push, `efa21af`): success. Steps passed: ARM64 build, architecture check, Frappe application verification (`phase1.py verify-image`), disposable site acceptance and restore, and immutable commit publication. |
| Published candidate image | `sha-efa21af42bc046364bca6107866f27cbb35bf2e0`, digest `sha256:2e9511aaefcba882118590bb29039d0427a679402805c97452e9f3e8ab6527f`. |
| Promotion to `16-dev` | Not run. Protected environment jobs were skipped; promotion is not authorised. |

The candidate build failed earlier on `999fb65` (run `51361288086`) at the records probe, because `HD Article Category` is hash-named. PR #8 looks the default category up by `category_name`. The SLA, priority and status checks match helpdesk v16.3.0 naming.

## Not executed

- **Cloudflare deployment.** `cf auth whoami` reports `authenticated: false`. The deployment command is `cf deploy --prebuilt --no-provision`, which requires authentication (see `docs/operations/CLOUDFLARE_DEPLOYMENT.md`).
- **Post-deploy verification.** The health, features and security header checks in the runbook have not been run against `test-api.proinspect.systems` or `test.proinspect.systems`.
- **Temporary-account deployment.** Not used. The `cf` CLI suggested `cf deploy --temporary-account`; this conflicts with the no-provisioning rule and was not run.

## Open blockers

| ID | Blocker | Needed to unblock |
| --- | --- | --- |
| OB-18 | `cf` not authenticated. Two device-code attempts timed out. | Owner completes Cloudflare login in a browser, or supplies a scoped `CLOUDFLARE_API_TOKEN` through the protected environment. |
| OB-19 | `main` has no branch protection or rulesets. `frappe-accepted` and `frappe-approved` environments are absent. | Owner configures protection and environments. |
| OB-20 | Merges to `main` trigger the Frappe candidate job. Promotion is not authorised. | Owner approval before any promotion to `16-dev`. |
| OB-21 | Unverified whether a Cloudflare Git build connected to `main` would auto-deploy the Worker. | Confirm the Cloudflare build configuration after authentication. |

## Local environment caveats

- Local Node is v24.14.1. The pinned engine is `>=22.19.0 <23`. Checks pass locally, but the pin is the reference.
- The local Docker daemon is not running, so no image was built locally. All Frappe image evidence is from CI.
- The host has 8 GiB RAM.

## Next steps

1. Owner completes Cloudflare authentication (OB-18).
2. Verify with `cf auth whoami`, then run `npm run deploy:check` and `npm run deploy` (`--no-provision`).
3. Run the post-deploy checks in `docs/operations/CLOUDFLARE_DEPLOYMENT.md` and record the output here.
4. Resolve OB-19 to OB-21 before any promotion.

No secrets, resource identifiers or customer data are recorded in this document.
