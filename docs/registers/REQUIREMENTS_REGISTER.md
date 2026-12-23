# Requirements register

Status: technical Phase 1 traceability only. **No business requirements are approved in this repository.** Private business source material remains reference-only until explicitly approved and converted into publication-safe requirement identifiers. Do not infer services, prices, subscriptions, contractual terms, property/tenancy workflows, financial rules or user relationships from this document or from the code.

## Authority and status

- Governance: [AGENTS.md](../../AGENTS.md), [DECISIONS.md](../architecture/DECISIONS.md), [REPOSITORY_GOVERNANCE.md](../REPOSITORY_GOVERNANCE.md).
- Acceptance status legend: `Implemented`, `Statically validated`, `Runtime-tested`, `Externally validated`, `Blocked`, `N/A`.
- Evidence is recorded in the [acceptance report](../implementation/phase1-acceptance-report.md), [acceptance evidence register](ACCEPTANCE_EVIDENCE_REGISTER.md) and [closeout report](../implementation/phase1-closeout-results.md). No blocked item is counted as complete.

## Phase 1 technical requirements

| ID | Workstream | Requirement | Acceptance checks | Current status |
| --- | --- | --- | --- | --- |
| P1-A | Review and release | Preserve the historical verified Frappe baseline without rewriting evidence; lock exact source/Python inputs; pin runtime images; enforce candidate/accepted/approved release channels with protected approval gates and immutable commit tags. | A1–A6 | A1–A4 statically validated; A5–A6 blocked |
| P1-B | Flow Server | Provide procps, permanent supervised Flow server lifecycle, shared socket volume, timestamped Redis event relay and authenticated callback handling; keep paid model-provider flow out of scope for Phase 1 smoke acceptance. | B1–B3 | B1 statically validated; B2 blocked; B3 N/A |
| P1-C | Keycloak | Provide an opt-in pinned PostgreSQL-backed Keycloak profile, least-privilege database role, hardened realm and OIDC clients, synthetic-only runtime checks and native Frappe Social Login Key configuration. | C1–C4 | C1–C2 statically validated; C3 blocked; C4 implemented (not runtime-applied) |
| P1-D | Documenso | Provide an opt-in pinned PostgreSQL-backed signing profile, isolated database role, local synthetic certificate handling, verified webhook adapters and gated runtime checks. | D1–D3 | D1–D2 statically validated; D3 blocked |
| P1-E | ProInspect Connect | Provide only technical Frappe app foundations: contracts, feature flags default off, adapters, versioned technical endpoints, verified webhook receiver, technical DocTypes, migration patch and offline tests. Include the app in candidate build inputs (`localApps`) and disposable acceptance without adding it to the historical baseline or existing site. | E1–E2 | E1 statically validated; E2 blocked (included in candidate inputs; no candidate build/publication/site install/runtime acceptance) |
| P1-F | Shared frontend shells | Provide disabled application shell boundaries, shared registry/design system/app shell, deterministic static builds and a loopback-only local preview server; no fake authentication or enabled business UI. | F1–F3 | F1 statically validated; F2 runtime-tested locally; F3 blocked |
| P1-G | Cloudflare and storage | Provide a private R2-compatible object interface with checksum/size/no-public-URL guarantees and a D1 technical foundation migration; preserve existing provisioned Cloudflare resources; defer live cutover and independent backup verification. | G1–G4 | G1–G2 statically validated; G3 externally validated historical evidence; G4 blocked |
| P1-H | Security and recovery | Keep credentials out of Git; provide redaction/request correlation; provide backup manifest/checksum verification and isolated PostgreSQL restore tooling; document capacity and independent encrypted backup requirements. | H1–H4 | H1–H2 statically validated; H3–H4 blocked |
| P1-I | Acceptance and deployment | Require disposable ARM64 candidate site acceptance (install, migration, Flow, routes, backup, restore) before controlled digest promotion and existing-site cutover; preserve existing site/volumes/network. | I1–I2 | Blocked |
| P1-J | Documentation and closeout | Deliver the mandatory honest closeout report and a 24-step macOS-compatible deployment sequence, plus registers and operational guides. | J1 | Delivered in this candidate tree; counted as statically validated by J1 |

## Approved architectural decisions applied

- ADR-001: single clean-slate repository; no automatic legacy imports.
- ADR-002: seven application areas, one shared core.
- ADR-003: Cloudflare Free as primary development edge; test-prefixed hostnames; existing canonical domain discrepancy remains unresolved.
- ADR-004: ERPNext for accounting (selected integration; not configured by this Phase 1 foundation).
- ADR-005: Keycloak for identity.
- ADR-006: Documenso for signatures.
- ADR-008: Cloudflare D1 and R2 for platform storage; existing provisioning evidence retained.
- ADR-009: supported conventional runtime required for stateful services; hosting provider still unselected.
- ADR-018: test-prefixed host names on `proinspect.systems`.

## Not approved or not inferable

- ADR-010, ADR-011, ADR-012, ADR-013, ADR-015 and ADR-016 remain proposed or unresolved as recorded in [DECISIONS.md](../architecture/DECISIONS.md). In particular, Phase 1 shells use dependency-free static ESM; this is not approval of React/Vite/TypeScript.
- No property, tenancy, leasing, booking, onboarding, accounting, pricing, subscription, contractor, supplier, customer, payment or service-level business rule is defined here.
- No production hosting, production domains, real customer data, legal execution requirements, trial balances, trust accounting, privacy/data-residency position or signing certificate is approved.
- `test-contractors.proinspect.systems` is declared in the candidate application registry; corresponding Cloudflare/DNS routing is not verified or changed by this work.

## Traceability

| Artefact | Purpose |
| --- | --- |
| [phase1-acceptance-report.md](../implementation/phase1-acceptance-report.md) | Generated 32-check status matrix and local evidence |
| [phase1-closeout-results.md](../implementation/phase1-closeout-results.md) | Honest closeout classification, executed commands, blockers |
| [ACCEPTANCE_EVIDENCE_REGISTER.md](ACCEPTANCE_EVIDENCE_REGISTER.md) | Per-check evidence and non-executed gates |
| [OPEN_BLOCKERS_REGISTER.md](OPEN_BLOCKERS_REGISTER.md) | External and runtime blockers preventing completion |
| [DEPLOYMENT_SEQUENCE.md](../operations/DEPLOYMENT_SEQUENCE.md) | 24-step operator runbook (not executed) |
