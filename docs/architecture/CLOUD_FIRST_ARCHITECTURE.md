# Cloud-first architecture — Phase 1 Cloudflare implementation

Status: implemented in the Phase 1 candidate. The development Worker is built and verified locally with synthetic resource values. Remote deployment is recorded in [phase1-cloudflare-deployment-results.md](../implementation/phase1-cloudflare-deployment-results.md) and is not claimed here.

## Principle

The development backend runs on Cloudflare. The local workstation (8 GiB RAM, limited disk) is only used for editing, unit tests, static builds and a loopback preview. It is not required to run the complete backend.

## Components

| Component | Owner | Phase 1 state |
| --- | --- | --- |
| Central Worker `proinspect-property-platform` (`core/worker.mjs`) | ProInspect Core | Serves the versioned API at `/api/v1` and routes hostnames to the 8 application shells. |
| Application shells (`packages/app-shell`, registry in `packages/application-registry`) | Each application area | 8 shells, all `enabled: false`. Technical notice only; no business functionality. |
| D1 binding `DB` | ProInspect Core | Dedicated development database. Migration is technical only; no business records are written. |
| R2 binding `DOCUMENTS` | ProInspect Core | Dedicated private bucket. Document access is disabled by feature flag. |
| Identity (Keycloak) | Identity | Not connected. Protected API routes fail closed. |
| Frappe, Documenso | Frappe / signing workstreams | Not connected. Independent of the Cloudflare deployment (see [DEPLOYMENT_SEQUENCE.md](../operations/DEPLOYMENT_SEQUENCE.md)). |

## Routing

- `core/cloudflare.config.ts` defines one Worker, bound to D1 and R2 only. No extra Workers, D1 databases, R2 buckets or tunnels are created.
- Hostnames in `packages/application-registry` map to shells. The 8 application hostnames are `test.`, `test-admin.`, `test-clients.`, `test-tenants.`, `test-contractors.`, `test-leasing.`, `test-bookings.` and `test-onboarding.` under `proinspect.systems`.
- Service hostnames `test-api.`, `test-auth.`, `test-frappe.` and `test-sign.` are declared in the registry. `test-api.` serves the API; the other three are placeholders until their runtimes exist.
- The live Cloudflare route state of `test-contractors.` has not been verified. Earlier evidence recorded 11 hosts.

## API surface (`core/api.mjs`)

All routes are under `/api/v1`:

- `GET /health` — foundation health.
- `GET /applications` — public application metadata (`id`, `name`, `hostname`, `access`, `enabled`, `features: []`).
- `GET /services` — declared service hostnames.
- `GET /integrations` — every integration reports `not-connected`.
- `GET /features` — `businessFeatures`, `documentStorage` and `integrationWebhooks` are all `false`.
- `GET /session` — fails closed (no identity provider is wired).

Security rules:

- Unknown routes return an error envelope. Protected routes never return a success result without a verified session.
- CORS is an allowlist of the registered application origins.
- Responses carry `nosniff`, `no-referrer`, `DENY` framing, HSTS and a restrictive CSP.
- Secrets, configuration values and internal identifiers are not returned.

## Data and storage boundaries

- D1 holds platform configuration only. Ownership of business entities is not yet approved, so no business tables are defined.
- R2 holds private documents. Object keys and metadata are not public.
- No duplicate authoritative writes are introduced. ERPNext, Frappe CRM, Helpdesk, Keycloak and Documenso remain the owners of their records.

## Feature flags

Feature flags default to off and are enforced by build and tests:

- `businessFeatures`, `documentStorage`, `integrationWebhooks` — all `false`.
- Application shells — all `enabled: false`.

Enabling any flag requires a business requirement approved under the project governance. None is approved.

## Limits

- No identity provider is connected, so there is no authenticated user flow.
- No business workflow, accounting, signing or CRM integration is live.
- Compliance, data residency and trust-accounting requirements remain unvalidated (ADR-016).
- Workers Paid, Cloudflare Containers and any additional hosting provider are not activated or selected.
