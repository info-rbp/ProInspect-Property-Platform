# Architecture baseline — Phase 1.1

One repository, one logical application ecosystem, seven application areas (ADR-002). The repository is a modular monorepo; it is not a requirement to run every component in a single process. The remote Worker is a single development environment.

The Phase 1 candidate implements technical foundations across 8 disabled application shell boundaries (including a Contractor Portal shell) plus shared packages. The mapping of those technical shells to the seven approved business areas is not yet approved.

```mermaid
flowchart TD
  Apps[Seven application modules] --> API[ProInspect Core API]
  API --> D1[Cloudflare D1]
  API --> R2[Cloudflare R2]
  API --> Frappe[Authenticated Frappe APIs]
  API --> Sign[Documenso]
  Apps --> Identity[Keycloak]
  API --> Identity
  Frappe --> MariaDB[Supported MariaDB]
  Identity --> PG1[Dedicated PostgreSQL database]
  Sign --> PG2[Dedicated PostgreSQL database]
```

## Boundaries
- Cloudflare Workers/Static Assets: development edge and portal hosting.
- ProInspect Core: API contracts, server-side authorisation, configuration, document access, events, integration coordination and audit.
- D1: platform configuration, access scope references, portal data and integration metadata, subject to capacity and data-ownership decisions.
- R2: private platform documents and file metadata references.
- Frappe: native Desk, ERPNext, CRM, Helpdesk and approved compatible apps. Use version-pinned upstream releases, plus a custom ProInspect Connect app only where needed.
- Keycloak: canonical identity and credentials. OIDC authentication; application authorisation remains server-side.
- Documenso: signing transactions and audit evidence. Verify API and edition requirements before committing to a workflow.
- Supporting server: selected applications require conventional compute, persistent storage, supported databases and background workers. Cloudflare Free does not eliminate this requirement. Host/provider remains unresolved.
- Stripe and Google Workspace: candidate integrations; sandbox and approval required before live use.

## Data ownership
ERPNext owns ordinary accounting; Frappe CRM owns sales leads; Helpdesk owns service tickets; Keycloak owns identity; Documenso owns signing state; D1 owns platform-specific configuration. No duplicate authoritative writes. Detailed property, tenancy and service entity ownership is not yet approved. Trust accounting and tenancy execution requirements are not assumed supported.

## Development environment
One remote development environment on Cloudflare, using the dedicated D1 and private R2 resources. Historical Cloudflare evidence records 11 test-prefixed custom hostnames under `proinspect.systems`; the candidate registry declares 12 hosts (adding `test-contractors.proinspect.systems`), but no live routing change was made. The canonical domain discrepancy (`proinspect.system` versus `proinspect.systems`) remains unresolved and no domain decision is changed here. Local testing uses synthetic data and does not mutate remote records. Existing live applications and domains are outside scope. The supporting services use placeholder hostnames until their runtimes are installed. GitHub CI validates the foundation; Frappe candidate release channels and historical Cloudflare deployment are documented separately. No real customer or confidential data is allowed.

## Candidate implementation references (2026-12-23, updated 2026-12-24)

- [Cloud-first architecture](CLOUD_FIRST_ARCHITECTURE.md) — Cloudflare Worker API, shell routing and the independent Frappe workstream (2026-12-24).
- [Cloudflare deployment](../operations/CLOUDFLARE_DEPLOYMENT.md) and [local lite development](../operations/LOCAL_LITE_DEVELOPMENT.md) — `cf` CLI workflow; deployment blocked until Cloudflare authentication is supplied.
- [Frontend shells](FRONTEND_SHELLS.md) — 8 disabled shells, registry, deterministic build, loopback preview.
- [API and contracts](API_AND_CONTRACTS.md) — envelopes, API foundation/client, ProInspect Connect Frappe technical endpoints included in candidate build inputs.
- [Storage and Cloudflare](STORAGE_AND_CLOUDFLARE.md) — private R2-compatible interface, D1 technical migration, ownership and historical Cloudflare evidence.
- [Integration adapters](INTEGRATION_ADAPTERS.md) — disabled-by-default JS/Python adapters and webhook verification.
- [Keycloak](../integrations/KEYCLOAK.md), [Documenso](../integrations/DOCUMENSO.md), [Frappe](../integrations/FRAPPE.md) — candidate runtime and integration guides.
- [Operations](../operations/DEPLOYMENT_SEQUENCE.md), [registers](../registers/README.md), [closeout](../implementation/phase1-closeout-results.md) — 24-step runbook (unexecuted), evidence/blockers and local verification.

## Evidence and limitations

The implementation is a **candidate** (2026-12-23 closeout; Cloudflare Worker API and shell routing added 2026-12-24, see [phase1-cloudflare-deployment-results.md](../implementation/phase1-cloudflare-deployment-results.md)). Local static/unit checks and loopback preview tests passed; no deployment, real authentication, live storage/API wiring, runtime backup/restore or Cloudflare/DNS/tunnel cutover was executed. See [phase1-closeout-results.md](../implementation/phase1-closeout-results.md), [phase1-acceptance-report.md](../implementation/phase1-acceptance-report.md), [OPEN_BLOCKERS_REGISTER.md](../registers/OPEN_BLOCKERS_REGISTER.md) and [DEPLOYMENT_SEQUENCE.md](../operations/DEPLOYMENT_SEQUENCE.md).

## Reference documentation
- https://developers.cloudflare.com/workers/
- https://developers.cloudflare.com/d1/
- https://developers.cloudflare.com/r2/
- https://github.com/frappe/frappe_docker
- https://www.keycloak.org/documentation
- https://github.com/documenso/documenso
