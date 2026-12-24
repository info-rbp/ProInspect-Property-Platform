# Dependency register

Status: candidate pins validated statically. No candidate image was built, no supporting image was pulled/run during the 2026-12-23 closeout, and no live dependency installation occurred.

## Runtime image pins

All runtime pins are immutable `repo@sha256:<64 hex>` references in [.env.example](../../infrastructure/runtime/.env.example) and [versions.lock.json](../../infrastructure/runtime/versions.lock.json), enforced by `validate-pins.py`. Compose rejects missing pins and `:latest` is rejected by validation.

| Service | Candidate reference | Notes |
| --- | --- | --- |
| MariaDB | `mariadb@sha256:2b25eed044d8a905fc485627cd479a424b44561ae5f5a39b63cc3e89edbb20d8` | Mapping recorded in `sources.lock.json` from `mariadb:11.8`; existing service settings preserved (`utf8mb4`, `utf8mb4_unicode_ci`, skipped client handshake, snapshot isolation off) |
| PostgreSQL | `postgres@sha256:00bac32e99d4924150fa2a55aa5ae7ef0cea493b04f9484af55219ca20152a57` | Mapping recorded in `sources.lock.json` from `postgres:17` |
| Redis | `redis@sha256:5624857f9a20b7d187dcf8d14b2aa7a5e4bf853ffb8658ceb83b6dfa74d6ab22` | Mapping recorded in `sources.lock.json` from `redis:8.6-alpine`; used for cache and queue services |
| Mailpit | `axllent/mailpit@sha256:1f1a10999bb1ff72519f4d2693b1e08d878dd90f3beeb6abb5ecf1889f960721` | Mapping recorded in `sources.lock.json` from `axllent/mailpit:latest`; no version tag assertion beyond observed digest |
| cloudflared | `cloudflare/cloudflared@sha256:1984c699f48667554b8249e4f4953bf3d217ec20a9f6974a3770fb79712087e4` | Mapping recorded in `sources.lock.json` from `cloudflare/cloudflared:latest` |
| Keycloak | `quay.io/keycloak/keycloak:26.8.4@sha256:2fb894a2f22d48cecaf538fa7c552e6cbd8958dbd4f39f5c2718fbdf37778b17` | Digest resolved from multi-platform manifest metadata on 2026-12-23; profile `identity`; not pulled/run |
| Documenso | `ghcr.io/documenso/documenso:v2.23.1@sha256:0a3221a7075fd88f029bfb132c1bf863f70cc8b2c2302535b983b6b47eca52c2` | Digest resolved from multi-platform manifest metadata on 2026-12-23; profile `signing`; not pulled/run |

Frappe candidate images use base images pinned in [sources.lock.json](../../infrastructure/frappe/sources.lock.json):

- `frappe/build:version-16` → `frappe/build@sha256:4532d5555aaca3bf2278bed13eacb91253321ae710ee15faebf9774b243769eb`
- `frappe/base:version-16` → `frappe/base@sha256:31fc5c7c4d8bb175d70594d83e395ea2d549546cf5f07887a53c0e67cf17ec08`

`compose.frappe.yaml` refuses `16-dev`/`sha-*` tags directly; deployment selects an accepted `FRAPPE_IMAGE` digest. `16-dev` is only a convenience tag promoted from an accepted digest via the protected approval job.

## Frappe application and Flow pins

From [sources.lock.json](../../infrastructure/frappe/sources.lock.json) (candidate; historical application Git commits were not recorded in the historical image logs):

| Component | Ref | Version | Commit SHA | Declared dependency order |
| --- | --- | --- | --- | --- |
| frappe | `v16.68.0` | 16.68.0 | `1e59ebb8121933131de8bea83d58e8e6c80ac43b` | — |
| erpnext | `v16.64.0` | 16.64.0 | `d22758970c61af330a666f1e2720eb8ed78750c4` | frappe |
| hrms | `v16.61.0` | 16.61.0 | `89e50d1d9ab6c6e9cc843f38d47b910baf6e88ba` | frappe, erpnext |
| crm | `v16.10.0` | 16.10.0 | `3f710ff8f656032a52e9ba7a582d760d78df0d2a` | frappe |
| telephony | `develop` (pinned by SHA) | 0.0.1 | `ce3eed5283b4145c4d9fd9e79f3fc24aff0a5896` | frappe |
| helpdesk | `v16.3.0` | 16.3.0 | `937f42f453c59e0ab4267360a50b687f6d5b3f45` | frappe, telephony |
| insights | `v3.52.2` | 3.52.2 | `92b117a039cf0fbb075f3c39661140f4d83474dc` | frappe |
| wiki | `v3.7.0` | 3.7.0 | `4ddc7dc06fcc4585eb293f5d3a5932abe43ab35c` | frappe |
| payments | `v16.0.2` | 16.0.2 | `b51f7a9887e1182d114598f0b8ab3ff06150ca0e` | frappe |
| lms | `v16.8.0` | 16.8.0 | `85fd526caa8283a18e4a7cf3a2115dba1a88d243` | frappe, payments |
| erpnext_australian_localisation | `v16.3.4` | 16.3.4 | `fe3c72b747fdca96dd873bc9105fe7c63eaebe97` | erpnext |
| builder | `v1.40.1` | 1.40.1 | `1ecc0a51c50efa68fd5d5c8a2cba5d903f927d30` | frappe |
| frappe-flow | Frappe `flow/harness` subtree | 0.1.31 | same as frappe commit | frappe, redis-queue, procps |

- `frappe_docker` build checkout pin: `fb59606e4559f37d12cea0e140e149550b2f7d5e` in `frappe-docker-revision.txt`.
- Python distributions: [python.lock](../../infrastructure/frappe/python.lock) contains **269** observed ARM64 distributions, including app constraints and `frappe-flow==0.1.31`. `python3 infrastructure/frappe/lock.py audit` passed; 8 regression tests in `test_phase1.py` passed.
- Lock URL rule: app repository URLs may use any valid GitHub owner; the repository name must PEP 503-normalize to the app identifier (e.g. `https://github.com/Arus-Info/ERPNext-Australian-Localisation` for `erpnext_australian_localisation`, `https://github.com/frappe/builder` for `builder`). This relaxation applies only to verified organisation-published repositories; Frappe-org apps still use `github.com/frappe/<name>`.
- Shared pin changes: `duckdb` re-pinned 1.4.5 → 1.4.3 (Builder `duckdb==1.4.3`; Frappe/Insights allow `duckdb~=1.4.3`).
- Python pins are version pins without artifact hashes; upstream apt indexes/procps, JavaScript tooling and optional/generated downloads are not claimed bit-reproducible. See risk register.
- Container/runtime base: `procps` installed permanently; observed runtime UID/GID 1000/0 recorded in infrastructure evidence.

## Node / npm and CI actions

- Repository engine target: Node `>=22.19.0 <23` (`.node-version` = `22`). Local closeout tests were executed on Node v24.14.1 (npm 11.11.0) and passed; CI uses Node 22. Do not treat local Node 24 as target-runtime approval. `npm ci --no-audit --no-fund` installed 73 locked packages with an expected `EBADENGINE` warning on Node 24; `package-lock.json` links all eight app workspaces, seven packages (including `@proinspect/api-foundation` and `@proinspect/storage`) and `core`. `npm run build` passed with synthetic non-secret D1/R2 values.
- npm dependencies are locked by `package-lock.json` (lockfileVersion 3). Direct core tooling pins in `core/package.json`: `cf` 1.3.0, `@cloudflare/vite-plugin` 2.0.1, `vite` 8.4.5.
- Foundation/app packages use Node's built-in test runner and static ESM; no React/Vite build was introduced for shells. `npm run build:apps` is dependency-free and emits deterministic static files.
- GitHub Actions are pinned by commit SHA with version comments:
  - `actions/checkout@3d3c42e5aac5ba805825da76410c181273ba90b1` (`v7.0.1`)
  - `actions/setup-node@8fccf151e3ba8038c300f83b40c8fd1e94f9c5ce` (`v7.2.0`)
  - `actions/upload-artifact@cf430e030ddbb5b0abf93d22962f4752f3646cd9` (`v7.0.2`)

## Custom ProInspect Connect app

- Python `>=3.11`; no runtime third-party dependencies declared; targets Frappe `>=16.0.0,<17.0.0`.
- Version `0.1.0`; included in candidate build inputs (`sources.lock.json` `localApps`, Containerfile `/tmp/local-apps` editable install, workflow build-context copy, generalized `lock.py`/`phase1.py` verification and disposable acceptance). Not built/published/installed on any site.
- Build backend pinned to `flit_core==3.12.0` in `pyproject.toml` (PEP 517 isolated build; version-pinned but not hash-locked from PyPI).
- Technical DocTypes, APIs, adapters and tests are framework-independent where possible; 12 offline unit tests passed without a Frappe site.

## Validation commands

```bash
bash -c '
  set -euo pipefail
  python3 infrastructure/frappe/lock.py audit
  python3 infrastructure/runtime/scripts/validate-pins.py
  python3 infrastructure/runtime/scripts/validate-compose.py
  npm test
'
```
