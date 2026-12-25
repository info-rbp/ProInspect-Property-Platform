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
| ADR-020 | Cloud-first Phase 1: Cloudflare Worker serves the API and eight disabled shells; Frappe runtime is an independent workstream that does not gate Cloudflare deployment | Adopted for the 2026-12-24 Phase 1 Cloudflare brief; technical choice only, not business-requirement approval |
| ADR-021 | Phase 1 installation and supporting infrastructure; Phase 2 workflows, dedicated final-stage application testing | Owner approved 2026-12-25; build/install and existing security guards retained |
| ADR-022 | Adopt PropMS, Frappoint, Frappe Appointment and Frappe Suite; isolate incompatible runtime dependencies | Owner approved 2026-12-25; Suite infrastructure independent; no operational workflow or persistent hosting approval |
| ADR-023 | Single-owner controlled Wiki approval with stable specification identifiers and immutable approved snapshots | Owner approved 2026-12-25; configurable explicit owner, audit, existing separation supported |
| ADR-024 | Owner accepts observed software licensing for intended use, including PropMS; separate Phase 1 licence review removed | Owner approved 2026-12-25; retain notices; no independent legal certification; operational/privacy obligations remain separate |

Do not treat a proposed or unresolved decision as approved. Update this register with rationale and acceptance evidence before implementing irreversible choices.

## Implementation notes (2026-12-23 candidate closeout)

2026-12-24: ADR-020 added for the Cloudflare implementation; the Worker API and shell routing are candidate code with no identity provider, real authentication or business feature. No other ADR state was changed by the Phase 1 candidate work; local verification and blockers are in the [closeout report](../implementation/phase1-closeout-results.md).

- **ADR-002 / frontend shells:** ADR-002 continues to define seven application areas. The candidate technical registry declares 8 disabled shells including Contractor Portal; business module mapping is not approved.
- **ADR-003 / ADR-018:** The canonical domain discrepancy (`proinspect.system` vs `proinspect.systems`) remains unresolved. No live DNS or tunnel change was performed. Historical Cloudflare evidence lists 11 test hosts; the candidate registry adds `test-contractors.proinspect.systems` (12 hosts) without a verified live route.
- **ADR-008:** Historical D1/R2 provisioning/bindings remain external evidence. The candidate private storage interface and D1 technical migration were tested locally only; no remote D1/R2 mutation occurred.
- **ADR-009:** The owner selected the local computer for the development runtime (existing environment preserved). General production hosting/provider selection remains unresolved; no external VPS or paid hosting was purchased.
- **ADR-010 / ADR-011 / ADR-012 / ADR-013 / ADR-015 / ADR-016:** Remain proposed, unresolved or pending validation. In particular, dependency-free static ESM shell scaffolding is **not** approval of React/Vite/TypeScript (ADR-011), no business entities/ownership (ADR-012) or integrations (ADR-015) were implemented, and Documenso/licensing/legal/privacy requirements remain unvalidated.
- **ADR-019:** Backup manifest/tamper tooling and isolated restore-drill script were unit/statically tested; live backup, independent encrypted copy, D1 export and restore verification remain blocked.

## Owner scope update (2026-12-25)

[Owner-directed revised Phase 1 scope](../implementation/phase1-owner-revised-scope.md) supersedes earlier proposed evaluation-only restrictions, licensing review gate and comprehensive Phase 1 application test schedule. The prior 15-app candidate and Cloudflare evidence are immutable. Persistent hosting, protected release and operational cutover remain deferred.
