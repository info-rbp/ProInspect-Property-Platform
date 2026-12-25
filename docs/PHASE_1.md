# Phase 1 delivery and acceptance

**Current direction (25 December 2026):** [owner-directed revised scope](implementation/phase1-owner-revised-scope.md). Install the approved app set and establish supporting infrastructure; dedicated application/business testing moves to the final testing stage. The 18-app shared candidate and independent Suite/Mailroom disposable installations passed; prior candidate evidence is preserved. [Revised installation closeout](implementation/phase1-revised-installation-closeout.md). Persistent hosting remains deferred. The 23 December entries below are historical snapshots.

Status as of the 2026-12-23 candidate closeout. This page is a concise stage index; it is **not** a claim of Phase 1 runtime acceptance or deployment. Local static/unit evidence and the 32-check matrix are in [phase1-closeout-results.md](implementation/phase1-closeout-results.md) and [phase1-acceptance-report.md](implementation/phase1-acceptance-report.md). Blocked items are tracked in [OPEN_BLOCKERS_REGISTER.md](registers/OPEN_BLOCKERS_REGISTER.md).

| Stage | Scope | Candidate status (2026-12-23) |
| --- | --- | --- |
| 1.1 | Repository, architecture, governance, tooling and boundaries | Complete historically: lockfile and CI validated, foundation merged; direct commits authorised. Candidate Phase 1 packages/shells are added locally and remain uncommitted. |
| 1.2 | Single Cloudflare development environment | Historical provisioning evidence retained: Worker, D1, private documents bucket, separate private backup bucket and 11 test hostnames. Candidate registry declares a 12th host (`test-contractors.proinspect.systems`) not verified in Cloudflare. Live deployment correction, HTTPS/tunnel check, independent export backup and recovery validation remain blocked (G3 historical evidence; G4 blocked). |
| 1.3 | Supporting runtime and recovery | Candidate base runtime, opt-in Keycloak/Documenso profiles, pinned images, backup manifest/restore tooling and capacity gate are authored and statically tested. Existing local Frappe stack was preserved untouched. Live runtime/backup/restore acceptance is blocked by host capacity (~3.83 GiB Docker memory < 6 GiB; ~5.4–5.7 GiB free disk at 98% < 12 GiB), missing credentials and operator window (H3–H4). |
| 1.4 | Frappe and compatible add-ons | Historical verified image/site baseline preserved (Frappe 16.68.0, ERPNext 16.64.0, HRMS 16.61.0, CRM 16.10.0, Helpdesk 16.3.0, Insights 3.52.2, Telephony 0.0.1, Flow 0.1.31). Candidate build inputs, exact locks, Flow lifecycle/procps, release channels, operator CLI and disposable acceptance automation are authored and statically tested. No candidate build, site acceptance, promotion or cutover was executed (A5–A6, B2, I1–I2 blocked). |
| 1.5 | Keycloak and Documenso | Candidate opt-in Compose profiles, pinned digests, PostgreSQL roles/databases, hardened realm, synthetic certificate path, setup/integration scripts, SSO setup code and webhook adapters are authored/statically tested. Services were not started and no real/synthetic identity or signing lifecycle was executed (C3, D3 blocked; C4 implemented not applied). Licensing/legal validation remains open. |
| 1.6 | Core API, permissions, D1, R2 and adapters | Shared contracts, API foundation/client, private object-store interface, provider adapters and D1 technical foundation migration are implemented and locally unit/SQLite tested. The Worker now serves the versioned `/api/v1` foundation routes (health, applications, services, integrations, feature flags, fail-closed session) and hostname routing to the eight disabled shells (2026-12-24 Cloudflare implementation). No identity provider, real authentication, object-level live authorisation, live storage binding wiring or business endpoint exists (G1–G2 statically validated; F3/G4 blocked). |
| 1.7 | Application shells | Registry, design-system helpers, shared app-shell and eight disabled technical shells (including Contractor Portal) build deterministically; loopback-only preview routes were runtime-tested locally (F2). No browser E2E, real authentication, enabled navigation or business UI exists (F3 blocked; ADR-011 remains proposed). |
| 1.8 | Security, deployment and recovery acceptance | Security/secret hygiene, backup manifest/tamper tests, documentation, registers and 24-step Bash deployment sequence delivered. Live capacity/backup/restore, protected GitHub environments, independent encrypted copy, security/runtime verification and cutover remain blocked; nothing in the deployment sequence was executed (H1–H2 statically validated; H3–H4, A5–A6, I1–I2 blocked). |

## Cloudflare implementation (2026-12-24)

- Scope: Worker API and routing, eight disabled application shells, cloud-first and Cloudflare operations documents, and self-review record. Remote deployment is blocked until Cloudflare authentication is supplied.
- Results and blockers: [phase1-cloudflare-deployment-results.md](implementation/phase1-cloudflare-deployment-results.md). Architecture: [CLOUD_FIRST_ARCHITECTURE.md](architecture/CLOUD_FIRST_ARCHITECTURE.md). Runbook: [CLOUDFLARE_DEPLOYMENT.md](operations/CLOUDFLARE_DEPLOYMENT.md).

## Current evidence and operator documents

- [phase1-final-acceptance.md](implementation/phase1-final-acceptance.md) — final operational close-out (2026-12-23/24): accepted scope, D1 backup, deployment workflow (blocked on secret), gated admin status, deferred promotion.
- [phase1-closeout-results.md](implementation/phase1-closeout-results.md) — honest closeout, executed local commands, classification and blockers.
- [phase1-acceptance-report.md](implementation/phase1-acceptance-report.md) — generated 32-check matrix.
- [DEPLOYMENT_SEQUENCE.md](operations/DEPLOYMENT_SEQUENCE.md) — 24-step macOS-compatible Bash runbook (not executed).
- [registers](registers/README.md) — requirements, risk, environment, dependency, licensing, evidence and blockers.
- [phase1-infrastructure-results.md](implementation/phase1-infrastructure-results.md) — earlier detailed INF evidence (see reconciliation banner for superseded workflow/ShellCheck notes).

## Historical evidence — 2026-12-22 (retained, not re-executed)

- GitHub CI passed against locked dependencies; foundation merged into main.
- D1 and R2 bindings verified, direct SQL query successful, documents bucket private and initially empty.
- First Git-triggered build passed tests, compilation and dry run; upload aborted because the Worker was initially created using the script API. Verify corrected deployment and bindings before acceptance.
- Eleven test-prefixed custom domains registered with Cloudflare; service hostnames are placeholders until their software is installed. HTTPS reachability must be tested.
- Private backup bucket provisioned, D1 Time Travel bookmark retrieved and SQL export completed. Independent export copy, recurring backups and restoration test outstanding.
- Existing build credential is authorised by the owner but shared with another Worker. Dedicated least-privilege credential outstanding.
- No legacy business information imported. No real customer data. No separate remote environments required.
