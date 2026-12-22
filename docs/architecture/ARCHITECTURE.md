# Architecture baseline — Phase 1.1

One repository, one logical application ecosystem, seven application interfaces. The repository is a modular monorepo; it is not a requirement to run every component in a single process. The remote Worker is a single development environment.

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
One remote development environment on Cloudflare, using the dedicated D1 and private R2 resources. All routes use test-prefixed hostnames under proinspect.systems. Local testing uses synthetic data and does not mutate remote records. Existing live applications and domains are outside scope. The three supporting services use placeholder hostnames until their runtimes are installed. GitHub main triggers automated deployment. No real customer or confidential data is allowed.

## Reference documentation
- https://developers.cloudflare.com/workers/
- https://developers.cloudflare.com/d1/
- https://developers.cloudflare.com/r2/
- https://github.com/frappe/frappe_docker
- https://www.keycloak.org/documentation
- https://github.com/documenso/documenso
