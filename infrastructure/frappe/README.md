# ProInspect Frappe infrastructure

## Purpose

Version-controlled inputs for the historical verified Frappe image, the candidate build/runtime, and the permanent supervised Flow server. The historical verified image remains deployed on the existing development site; **candidate inputs have not been built, published, installed or cut over** in the 2026-12-23 closeout.

## Applications and Flow

- Frappe Framework: 16.68.0 (`v16.68.0`, commit `1e59ebb8121933131de8bea83d58e8e6c80ac43b`)
- ERPNext: 16.64.0 (`v16.64.0`)
- HRMS: 16.61.0 (`v16.61.0`)
- CRM: 16.10.0 (`v16.10.0`)
- Telephony: 0.0.1 (`develop` pinned by SHA, installed before Helpdesk)
- Helpdesk: 16.3.0 (`v16.3.0`)
- Insights: 3.52.2 (`v3.52.2`)
- Frappe Flow: 0.1.31 from the Frappe `flow/harness` subtree
- Exact candidate source SHAs, dependency order, base image digests and observed application versions are in [`sources.lock.json`](sources.lock.json); see the [dependency register](../../docs/registers/DEPENDENCY_REGISTER.md).

## Build and runtime inputs

- `Containerfile` — layered candidate image; final stage installs `procps` permanently and returns to `frappe` (observed UID/GID 1000/0).
- `apps.json` — candidate app manifest.
- `frappe-docker-revision.txt` — upstream `frappe_docker` checkout pin `fb59606e4559f37d12cea0e140e149550b2f7d5e`.
- `sources.lock.json`, `python.lock`, `lock.py` — exact upstream source locks and `localApps` manifest, 269 observed ARM64 Python distributions (version pins without artifact hashes), 8 offline tests, lock audit. Run `python3 lock.py audit` and `python3 test_phase1.py`.
- `phase1.py`, `test_phase1.py` — Flow lifecycle supervisor (`serve`, socket/PID ownership guards, flock, refuse live listener, no signalling recorded PID), probes and offline regression tests.
- `patches/` — Helpdesk email/Tag compatibility corrections; review both on every update, see [compatibility.md](compatibility.md).
- `verified-build.json` — immutable historical image evidence (image digest, source commit, workflow run, historical checks); **never edit it to describe an untested candidate**.

## Historical verified baseline (preserve)

Image `ghcr.io/info-rbp/proinspect-frappe@sha256:5e043088f96e9d177ed5323053222db2b4213b5d84dc306d87cadc818999774c`, source commit `b596cff7dc295b803d1ab4000aaed814d1344e05`, workflow run `51263508606`, local tag `proinspect/frappe:16-verified-baseline`. Preserve existing containers, network, volume, site and 11 GB image layers.

## Remote build and release controls

GitHub Actions (`.github/workflows/build-frappe.yml`) builds and accepts on a native Linux ARM64 GitHub-hosted runner. The workflow has three channels:

- `candidate` — push to `main` touching Frappe build inputs or manual `workflow_dispatch channel=candidate`; builds/tests candidate, copies local app sources into the build context, runs disposable site acceptance for the complete intended application set via `frappe_ci.py --apply`, then publishes only immutable `ghcr.io/info-rbp/proinspect-frappe:sha-<commit>` if not already present. Never modifies `16-dev`.
- `accept` — manual dispatch of an existing digest behind protected GitHub environment `frappe-accepted`; verifies digest existence via `imagetools inspect`, no rebuild/push.
- `approve` — manual dispatch behind protected environment `frappe-approved`; verifies digest existence and promotes it to `16-dev` via `imagetools create`, no rebuild.

Protected environments are external prerequisites not configured/verified in closeout; no workflow was dispatched and no image published. See [RELEASE_CONTROLS.md](../../docs/operations/RELEASE_CONTROLS.md).

## Container registry and local development

Registry `ghcr.io/info-rbp/proinspect-frappe`; immutable candidate tags `sha-<git-commit>`; `16-dev` is a convenience tag promoted from an approved digest and must not be deployed directly. Compose refuses `16-dev`/`sha-*` as `FRAPPE_IMAGE`; select an accepted digest. Follow the 24-step [deployment sequence](../../docs/operations/DEPLOYMENT_SEQUENCE.md) (not executed), keep the previous local image for recovery, and see the earlier [INF results](../../docs/implementation/phase1-infrastructure-results.md) (reconciliation note applies) and [Frappe integration guide](../../docs/integrations/FRAPPE.md).

## Custom app inclusion

`services/frappe/proinspect_connect` is included in the candidate build inputs: declared in `sources.lock.json` under `localApps`, copied into `/tmp/local-apps` by the Containerfile, installed editable via `lock.py install-local-apps`, verified by `lock.py verify` and `/opt/phase1.py verify-image`, and included in build asset compilation (`lock.py build-apps`) and disposable site acceptance. It is not part of the historical verified baseline image, no candidate image has been built or published, and it is not installed on any site. Feature flags remain off until an authorized candidate site installation and runtime acceptance (E2/OB-06). Future local apps are added through the same manifest list without hardcoding an app count; `apps.json` remains upstream-only because bench resolves local app sources from the build context.

## Security

Do not commit environment files, database passwords, Cloudflare credentials, private configs, customer information, backups or certificates. Keep `.env`/`.local` private and never run destructive volume/image cleanup. See [SECURITY_AND_SECRETS.md](../../docs/operations/SECURITY_AND_SECRETS.md) and [OPEN_BLOCKERS_REGISTER.md](../../docs/registers/OPEN_BLOCKERS_REGISTER.md).
