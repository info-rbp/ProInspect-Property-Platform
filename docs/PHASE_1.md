# Phase 1 delivery and acceptance

| Stage | Scope | Status |
| --- | --- | --- |
| 1.1 | Repository, architecture, governance, local tooling and module boundaries | Scaffold committed; PR review and latest CI evidence required |
| 1.2 | Cloudflare Free resources and environment isolation | Worker, D1 and private R2 provisioned; live bindings confirmed; deployment automation and environment isolation pending |
| 1.3 | Persistent supporting runtime and recovery | Blocked pending hosting selection |
| 1.4 | Frappe installation, compatible add-ons and dependency lock | Not started |
| 1.5 | Keycloak and Documenso installation/integration | Not started |
| 1.6 | Core API, permissions, D1, R2 and adapters | Minimal Worker health handler; storage runtime integration pending |
| 1.7 | Seven production application shells | Not started |
| 1.8 | Security, deployment, backup and restoration acceptance | Not started |

## Phase 1.1 acceptance
- Repository contains only clean-slate technical scaffolding and publication-safe governance.
- All seven application boundaries share a registry.
- Local preview and automated tests run on the documented Node version.
- CI checks pass on a reviewable PR.
- Owner configures main branch protection and reviews access settings.
- No remote business features or production secrets or business data committed.

## Phase 1.2 evidence — 2026-12-22
- Dedicated Worker provisioned.
- Dedicated D1 provisioned; direct read-only SQL check successful.
- Dedicated Standard R2 bucket provisioned; managed public domain disabled, no custom domains, empty object listing.
- D1 and R2 Worker bindings updated and verified by settings readback.
- Remaining: pinned deployment toolchain, build authorisation and trigger, Git-triggered deployment, runtime storage tests, local/staging/production isolation, recovery evidence, further resources where approved.

The Free D1 slot allowance is fully allocated. Do not delete existing databases or bind test/staging to the new remote platform database to work around this limit. No business data or legacy records were imported.
