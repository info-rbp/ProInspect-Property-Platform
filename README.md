# ProInspect Property Platform

A clean-slate, single-repository foundation for the ProInspect Property Services application. This repository is the new implementation workspace, not a migration of a legacy repository.

## Status

Phase 1 candidate closeout (2026-12-23), uncommitted on branch `phase1/infrastructure-consolidation` on top of `main` at `26798cb`. This is **not** deployment or runtime acceptance.

- Historical verified Frappe baseline and the existing local Frappe site are preserved untouched: `test-frappe.proinspect.systems`, containers `proinspect-frappe` / `proinspect-runtime`, network `proinspect-runtime-frappe`, volume `proinspect-frappe_sites`.
- Candidate foundations are implemented in the working tree: release controls, runtime pins and Compose profiles, Keycloak/Documenso candidate configuration, Flow lifecycle, `proinspect_connect` technical Frappe app included in candidate build inputs, shared frontend/API/storage/integrations packages, D1 technical migration, backup/restore tooling and documentation.
- Local static/unit checks pass (36 Node tests, 8 Frappe Phase 1 tests, 12 custom-app tests, pin/Compose validation, ShellCheck, actionlint, SQLite migration parse). Local loopback preview routes are runtime-tested.
- No candidate image build/publication, Keycloak/Documenso runtime, candidate site acceptance, live backup/restore, Cloudflare/DNS/tunnel change or cutover was executed. Host capacity gate currently fails (see below); all blocked items remain open.

Evidence: [Phase 1 closeout](docs/implementation/phase1-closeout-results.md), [32-check acceptance report](docs/implementation/phase1-acceptance-report.md), [deployment sequence](docs/operations/DEPLOYMENT_SEQUENCE.md) (24 steps, not executed), [open blockers](docs/registers/OPEN_BLOCKERS_REGISTER.md), [environment](docs/registers/ENVIRONMENT_REGISTER.md), [capacity and preflight](docs/operations/CAPACITY_AND_PREFLIGHT.md).

## Start locally

Use Node.js 22 and npm. Dependencies are pinned in `package-lock.json`.

```sh
npm ci
npm test
npm run build:apps
npm run dev
```

Open http://127.0.0.1:8787. This is a local technical preview only: all application shells are disabled, navigation/features are empty, and it uses no real authentication, data or remote services. Do not use the local unauthenticated preview with real data. `npm run dev` is optional and blocks while serving.

## Repository layout

| Path | Responsibility |
| --- | --- |
| `apps/` | Disabled application shell boundaries (eight technical shells in the candidate registry, including Contractor Portal; business module mapping unapproved) |
| `core/` | Shared backend boundary and minimal Cloudflare Worker health handler |
| `packages/` | Application registry, app shell, design system, contracts, API foundation/client, private storage interface |
| `services/` | Frappe build/runtime inputs and `proinspect_connect` technical app included in candidate build inputs; Keycloak/Documenso candidate notes |
| `integrations/` | Provider adapter foundations (Frappe, Keycloak, Documenso) disabled by default |
| `database/` | D1 technical foundation migrations (no business schema) |
| `infrastructure/` | Cloudflare notes, supporting runtime/Compose/pins, Frappe build/lock/Flow inputs |
| `docs/` | Architecture, operations, integrations, registers and Phase 1 evidence |
| `scripts/` | Shell build, local preview and 32-check acceptance tooling |
| `tests/` | Node unit/static/runtime tests |

Read [AGENTS.md](AGENTS.md), [architecture](docs/architecture/ARCHITECTURE.md), [decisions](docs/architecture/DECISIONS.md), [security and secrets](docs/operations/SECURITY_AND_SECRETS.md) and the [Phase 1 closeout](docs/implementation/phase1-closeout-results.md) before changing the platform.

## Requirements and licensing

No business requirements, prices, subscriptions, contracts, user relationships or operational workflows are approved in this repository. Private business material remains reference-only outside this public repository. Do not commit credentials, private keys, certificates, backups, tunnel tokens, customer data or private requirement contents. Observed upstream licence metadata and pending legal/licensing reviews are recorded in the [licensing register](docs/registers/LICENSING_REGISTER.md). Making this repository public does not grant a distribution licence for any software.
