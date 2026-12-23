# Release controls

Status: candidate controls authored and statically validated; no release, remote build, registry push or promotion was executed during the 2026-12-23 closeout. GitHub protected environment configuration is an external prerequisite and was not changed.

## Channels

| Channel | Trigger | Protected by | Allowed effect |
| --- | --- | --- | --- |
| `candidate` | Push to `main` touching Frappe build inputs, or manual `workflow_dispatch channel=candidate` | Workflow job permissions; no environment reviewers | Build native Linux ARM64 image, run source/lock checks, validate and accept the complete intended application set from the lock, then publish only immutable `ghcr.io/info-rbp/proinspect-frappe:sha-<commit>` if tag does not already exist |
| `accept` | Manual `workflow_dispatch channel=accept` with `digest` input | GitHub environment `frappe-accepted` | Verify immutable digest exists in GHCR and record acceptance evidence. No build, push or tag update. |
| `approve` | Manual `workflow_dispatch channel=approve` with `digest` input | GitHub environment `frappe-approved` | Verify digest exists and promote it to `16-dev` via `docker buildx imagetools create` without rebuilding |

Merging the Cloudflare implementation branch to `main` touches Frappe build inputs (`services/frappe/proinspect_connect` and the build lock), so the `candidate` job will run on merge. It publishes only an immutable `sha-<commit>` tag and never updates `16-dev`. Promotion, approval and cutover remain separate manual actions and were not executed. Worker deployment is handled by `.github/workflows/worker-deploy.yml` (main only, protected environment `cloudflare-development`); it is blocked until the `CLOUDFLARE_API_TOKEN` environment secret is set. The historical Cloudflare Git-triggered build integration (infrastructure/cloudflare/DEPLOYMENT.md) is not verifiable from this repository; confirm in the Cloudflare dashboard before merging that it does not auto-deploy `main` (see OB-15).

The candidate job never updates `16-dev`. The approval job never builds an image. Both manual channels validate the `sha256:<64 hex>` input format and verify the digest with `imagetools inspect` before recording evidence.

## Implementation

- [.github/workflows/build-frappe.yml](../../.github/workflows/build-frappe.yml)
- Static contract tests: [tests/release-controls.test.mjs](../../tests/release-controls.test.mjs)
- Historical verified image evidence remains in [infrastructure/frappe/verified-build.json](../../infrastructure/frappe/verified-build.json) and must not be edited to describe a candidate: `ghcr.io/info-rbp/proinspect-frappe@sha256:5e043088f96e9d177ed5323053222db2b4213b5d84dc306d87cadc818999774c`, commit `b596cff7dc295b803d1ab4000aaed814d1344e05`, workflow run `51263508606`.

Candidate job sequence: checkout with persisted credentials disabled, inspect runner, fetch pinned `frappe_docker` revision, audit source and Python locks, run lock/guard and custom app tests, validate CI Compose, copy build inputs plus local app sources from `sources.lock.json` `localApps`, build ARM64 image with `--load`, remove temporary Buildx builder before site acceptance, verify architecture and the complete intended application set via `/opt/phase1.py verify-image`, run disposable site acceptance via `frappe_ci.py --apply` covering every app in the manifest, compare image ID before/after, only then log in to GHCR and publish the immutable commit tag. Build logs are retained for 3 days; digest evidence artifacts for 30 days; acceptance/promotion artifacts for 90 days. App lists are derived from `sources.lock.json` (`apps` plus `localApps`); future apps require no hardcoded count change in workflow or lock checks.

## Least privilege and supply-chain rules

- Workflow default permissions are `contents: read`.
- Candidate job adds `packages: write` only because it builds, tests and publishes in one job on one runner; registry login happens after acceptance tests.
- Acceptance job has `packages: read` only.
- Approval job has `packages: write` only.
- Actions are pinned to commit SHAs with version comments (`actions/checkout`, `actions/setup-node`, `actions/upload-artifact`); workflow upgrades require review.
- No force pushes, mutable candidate tags or direct local publication are authorised.
- `16-dev` is a convenience alias only; deployment selectors use immutable digests from accepted release evidence.

## External setup required before first use

1. Create GitHub environments `frappe-accepted` and `frappe-approved` with required reviewers and restrict deployment branches to `main`.
2. Confirm the repository's `GITHUB_TOKEN` package permissions and GHCR package visibility permit the workflow jobs to inspect/publish as intended.
3. Confirm account/package retention for the immutable `sha-<commit>` images and evidence artifacts.
4. Record the first successful candidate run, acceptance reviewer, approval reviewer and resulting digest in the [ACCEPTANCE_EVIDENCE_REGISTER.md](../registers/ACCEPTANCE_EVIDENCE_REGISTER.md).

If the environments do not exist, GitHub applies default environment behavior; do not rely on an unconfigured environment as approval evidence. Until an authorized operator completes steps 5–10 of the [deployment sequence](DEPLOYMENT_SEQUENCE.md), no candidate release exists beyond the historical verified baseline.
