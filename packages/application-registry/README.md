# Application registry

Single source for technical application shell boundaries and supporting service hostnames (`index.mjs`). It is a frozen Phase 1 foundation, not approval of final domains or business module mapping.

- Registers 8 application shells (`public-website`, `admin-portal`, `client-portal`, `tenant-portal`, `contractor-portal`, `leasing-platform`, `booking-portal`, `client-onboarding`) all with `enabled: false`, empty navigation/features and test-prefixed `proinspect.systems` hostnames.
- Registers 4 supporting service hosts: `test-api`, `test-auth`, `test-frappe`, `test-sign`.
- All 12 hostnames are unique; tests enforce each `apps/<id>/app.json` and `app.config.mjs` match the registry.
- `test-contractors.proinspect.systems` is declared in the candidate registry but prior Cloudflare evidence lists 11 hosts and no live route was verified/configured (OB-16). Canonical domain discrepancy (`proinspect.system` vs `proinspect.systems`) remains unresolved (OB-11).
- ADR-002 names seven application areas; the candidate technical registry adds a Contractor Portal shell. Business module mapping is not approved.

See [FRONTEND_SHELLS.md](../../docs/architecture/FRONTEND_SHELLS.md) and `tests/shell-runtime.test.mjs` / `tests/foundation.test.mjs`.
