# Frontend application shells

Status: technical foundation implemented and locally tested (acceptance F1 statically validated; F2 local preview runtime tested). **No browser E2E, real authentication, business UI or enabled feature exists** (F3 blocked). ADR-011 (TypeScript/React/Vite/Worker API framework) remains **proposed, not approved**; Phase 1 uses a dependency-free static ESM scaffold rather than treating that ADR as selected.

## Application registry and boundaries

[packages/application-registry/index.mjs](../../packages/application-registry/index.mjs) is the single source for the eight application shells and four supporting service hostnames. Every shell is registered with `enabled: false`, empty navigation/features and test-prefixed hostname.

| App ID | Hostname | Intended access |
| --- | --- | --- |
| `public-website` | `test.proinspect.systems` | public |
| `admin-portal` | `test-admin.proinspect.systems` | staff |
| `client-portal` | `test-clients.proinspect.systems` | authenticated |
| `tenant-portal` | `test-tenants.proinspect.systems` | authenticated |
| `contractor-portal` | `test-contractors.proinspect.systems` | authenticated |
| `leasing-platform` | `test-leasing.proinspect.systems` | mixed |
| `booking-portal` | `test-bookings.proinspect.systems` | mixed |
| `client-onboarding` | `test-onboarding.proinspect.systems` | mixed |

Service hosts declared: `test-api.proinspect.systems` (Core API), `test-auth.proinspect.systems` (Keycloak placeholder), `test-frappe.proinspect.systems` (Frappe), `test-sign.proinspect.systems` (Documenso placeholder). All 12 hosts are unique. `test-contractors.proinspect.systems` is declared in the candidate registry but prior Cloudflare evidence lists 11 hosts and no live DNS/Worker route change was made (OB-16).

Each app directory `apps/<id>/` contains:

- `app.json` and `app.config.mjs` with matching frozen config (`id`, `name`, `hostname`, `access`, `enabled: false`, `features: []`, `navigation: []`); tests enforce sync with registry.
- `index.html` and `src/main.mjs` browser entrypoint calling `mountAppShell(config, { document })` via relative ESM import from `packages/app-shell` (no bundler required for shell).
- `package.json` workspace metadata and `README.md` boundary note.

No business rules, access policies, branding assets or legacy imports are included.

## Shared packages

| Package | Purpose | Key properties |
| --- | --- | --- |
| `packages/app-shell` | Rendering and state model | States `loading`, `ready`, `empty`, `error`, `unauthenticated`, `forbidden`; rejects enabled configs; renders accessible header/nav/main/footer, skip link, `role=status`/`alert`, disabled notice; returns explicit unauthenticated/forbidden without fake auth; inline CSS with focus/reduced-motion support |
| `packages/design-system` | Tokens/CSS and safe HTML helpers | CSS variables/components; HTML escaping for untrusted values; no external assets/fonts |
| `packages/application-registry` | App/service host registry | Frozen 8 apps + 4 services; derived `developmentHosts` |
| `packages/contracts` | Transport-neutral API contracts | See [API_AND_CONTRACTS.md](API_AND_CONTRACTS.md) |
| `packages/api-client` | Shared API client foundation | See [API_AND_CONTRACTS.md](API_AND_CONTRACTS.md) |
| `packages/api-foundation` | Core API handler foundation | See [API_AND_CONTRACTS.md](API_AND_CONTRACTS.md) |
| `packages/storage` | Private R2-compatible object store | See [STORAGE_AND_CLOUDFLARE.md](STORAGE_AND_CLOUDFLARE.md) |

## Deterministic shell build

`npm run build:apps` runs [scripts/build-apps.mjs](../../scripts/build-apps.mjs) with no network or external dependencies:

- reads registry, imports each `app.config.mjs`, verifies id/name/hostname/access match and `enabled === false`, refuses mismatches/enabled shells;
- picks initial state `ready` for public shell, `unauthenticated` for non-public shells;
- writes ignored `dist/apps/<id>/index.html` (mode `0644`) and `manifest.json` containing id, hostname, state, SHA-256 checksum and `businessFeaturesEnabled: false`;
- output is deterministic for the same config/content.

Last local closeout run built all eight shells with checksums:

| App | SHA-256 |
| --- | --- |
| public-website | `e08efd9736a9c5892da3f8be81f0829e95491bea8e13acb52c22c0acde218036` |
| admin-portal | `e4a4c3495c57daf7dd9ff9e169d617dea6d0c71b1589e1ebcf923c1f57576efe` |
| client-portal | `729151278cebdcacd54ceccda3419c927453bd69c63f77e70f9ec91d5a060173` |
| tenant-portal | `4cabadd287c58456164b7ef05e8aea75c5c44dcc68219ebef05ac2665a97ae0f` |
| contractor-portal | `ea0b222ca2776ec6b896730b2fa86d4c81375969abbc9dddbf3cacdaeac332f9` |
| leasing-platform | `53c3333f5e630a0141bbc645490b41605f703e4103ab27277f3ad238e74e5537` |
| booking-portal | `7017a5090a52c3be276deb6dbc8de50e209b83c35460e6864d6627a6bc3dee2a` |
| client-onboarding | `61da693b61adbb603975bd071d4a52834f5ea28093ca6c41938a2a82c03f0116` |

## Local preview server (loopback only)

`npm run dev` ([scripts/dev.mjs](../../scripts/dev.mjs)) binds `127.0.0.1:8787` (overridable with `PORT`) and is **unauthenticated technical preview only** — never use real data or expose it:

- `GET /` — foundation index with links to shell routes;
- `GET /api/v1/health` — explicit local/unconfigured state (`deployed: false`, `authentication: "not-implemented"`, `integrations: "not-configured"`);
- `GET /api/v1/applications` — id/name/enabled list (all false);
- `GET /apps/<id>` — rendered shell document;
- non-GET → 405 with `allow: GET`; unknown path → 404;
- headers include `cache-control: no-store`, `x-content-type-options: nosniff`, `referrer-policy: no-referrer`, restrictive CSP (`default-src 'none'; style-src 'unsafe-inline'; base-uri 'none'; form-action 'none'; frame-ancestors 'none'`).

Runtime test `tests/foundation.test.mjs` started this server on loopback and verified health, application list, all eight shell routes and 404/405 behavior (F2). Remote Worker remains the minimal health-only handler; no shell is deployed or authenticated.

## Blocked work / boundaries

- No React/Vite/TypeScript framework migration was performed; any framework selection needs reviewed decision and dependency lock in a later stage.
- No Keycloak OIDC callback, session handling, real authentication, authorization policy, data access, forms or business modules.
- No browser rendering/E2E/accessibility audit, visual design approval, real hostname TLS/cutover or remote Worker shell routes.
- All feature flags remain false; disabled routes are indistinguishable from absent routes when API foundation is used.

## Commands

```bash
bash -c '
  set -euo pipefail
  npm test
  npm run build:apps
  npm run dev
'
```

`npm run dev` is optional and blocks while serving; stop with Ctrl-C. See tests in `tests/foundation.test.mjs` and `tests/shell-runtime.test.mjs`.
