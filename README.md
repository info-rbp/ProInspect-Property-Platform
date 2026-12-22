# ProInspect Property Platform

A clean-slate, single-repository foundation for the ProInspect Property Services application. This repository is the new implementation workspace, not a migration of a legacy repository.

## Status

Phase 1: single development environment at https://test.proinspect.systems. The Worker, dedicated D1 database, private R2 document bucket and private backup bucket are provisioned. Application functionality is disabled; Frappe, identity and signing services are not installed. GitHub main triggers the development build.

## Start locally

Use Node.js 22 and npm. Dependencies are pinned in package-lock.json.

```sh
npm ci
npm test
npm run dev
```

Open http://127.0.0.1:8787. This is a local technical preview only; it uses no real authentication, data or remote services. Do not use the local unauthenticated preview with real data.

## Repository layout

| Path | Responsibility |
| --- | --- |
| apps/ | Seven application boundaries |
| core/ | Shared backend and service boundaries |
| packages/ | Shared application registry, contracts and reusable libraries |
| services/ | Frappe, Keycloak and Documenso runtime manifests and future customisations |
| integrations/ | Provider-specific adapters |
| database/ | D1 migrations and technical schema |
| infrastructure/ | Cloudflare and supporting runtime provisioning |
| docs/ | Architecture, governance, decisions and acceptance |
| scripts/ | Local development tooling |
| tests/ | Automated checks |

Read [AGENTS.md](AGENTS.md), [architecture](docs/architecture/ARCHITECTURE.md), [decisions](docs/architecture/DECISIONS.md), and [Phase 1 acceptance](docs/PHASE_1.md) before changing the platform.

## Public repository

Treat every commit, branch, issue, PR and CI log as public. Do not store credentials, production information, private business requirements or customer records here. Making a repository private later does not revoke previously downloaded copies. No software distribution licence is granted by this repository merely being public. Upstream software retains its own licensing obligations.
