# Architecture decision register

| ID | Decision | State |
| --- | --- | --- |
| ADR-001 | Single clean-slate ProInspect-owned repository; no automatic legacy imports | Approved |
| ADR-002 | Seven application areas, one shared core | Approved |
| ADR-003 | Cloudflare Free as primary infrastructure; proinspect.systems; test-prefixed hostnames | Approved |
| ADR-004 | ERPNext for accounting | Approved |
| ADR-005 | Keycloak for authentication | Approved |
| ADR-006 | Documenso for electronic signatures | Approved |
| ADR-007 | Repository initially public; owner controls visibility | Approved |
| ADR-008 | Cloudflare D1 and R2 for platform database and documents | Provisioned and bound; quotas monitored |
| ADR-009 | Separate supported runtime for Frappe, Keycloak and Documenso | Required; hosting provider unselected |
| ADR-010 | Native Frappe first; one compatible site where feasible | Proposed implementation approach |
| ADR-011 | TypeScript, React, Vite, shared packages and Worker API framework | Proposed; select and pin in subsequent stage |
| ADR-012 | D1/Frappe ownership for custom property and operational entities | Unresolved |
| ADR-013 | Documenso open-source API/licensing and Frappe app compatibility | Validation required |
| ADR-014 | Node 22, locked Cloudflare CLI/Vite tooling and automated CI | Bootstrap implementation; not final runtime selection |
| ADR-015 | Stripe and Google Workspace interfaces | Planned; confirm scope and credentials later |
| ADR-016 | Australian privacy, data residency and trust accounting requirements | Validation required |

| ADR-017 | Single remote development environment; direct commits to main authorised; optional PRs | Approved 2026-12-22 |
| ADR-018 | All test hostnames use test or test- prefix on proinspect.systems | Approved 2026-12-22 |
| ADR-019 | Private R2 backup destination and D1 Time Travel; verify independent exports and restoration | Approved scope; implementation ongoing |

Do not treat a proposed or unresolved decision as approved. Update this register with rationale and acceptance evidence before implementing irreversible choices.
