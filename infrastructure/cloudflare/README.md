# Cloudflare development infrastructure

> **Status note (2026-12-23):** This directory records historical Cloudflare provisioning/deployment evidence. No live Cloudflare, DNS, Worker or tunnel change was made during the Phase 1 closeout. The candidate repository adds storage/API foundations and a 12th technical hostname; those are not live Cloudflare configuration until separately authorized and verified. See [STORAGE_AND_CLOUDFLARE.md](../../docs/architecture/STORAGE_AND_CLOUDFLARE.md), [ENVIRONMENT_REGISTER.md](../../docs/registers/ENVIRONMENT_REGISTER.md) and [OPEN_BLOCKERS_REGISTER.md](../../docs/registers/OPEN_BLOCKERS_REGISTER.md).

One dedicated Worker, D1 database, private Standard R2 documents bucket and private Standard R2 backup bucket, provisioned historically in Oceania where applicable. Both application storage bindings (`DB` and `DOCUMENTS`) were verified historically; the backup bucket is intentionally not exposed to the application Worker. No separate remote environments are required. D1 Free has ten slots allocated; no additional database was requested. R2 Standard free usage is shared across the account, not guaranteed cost-free beyond monthly allowances. No paid upgrades or pruning were authorized.

## Routing

Hostnames are declared in the application registry and consumed by `core/cloudflare.config.ts`. The historical Cloudflare custom-domain evidence recorded 11 test-prefixed hostnames attached to the Worker; service addresses serve placeholders until their runtime is installed:

- `test.proinspect.systems`
- `test-admin.proinspect.systems`
- `test-clients.proinspect.systems`
- `test-tenants.proinspect.systems`
- `test-leasing.proinspect.systems`
- `test-bookings.proinspect.systems`
- `test-onboarding.proinspect.systems`
- `test-api.proinspect.systems`
- `test-auth.proinspect.systems`
- `test-frappe.proinspect.systems`
- `test-sign.proinspect.systems`

The **candidate registry currently declares 12 unique hosts**: the 11 above plus `test-contractors.proinspect.systems` (Contractor Portal shell). No live Cloudflare route, DNS record or tunnel rule was verified/configured for that 12th host (OB-16), and the canonical domain discrepancy between `proinspect.system` and `proinspect.systems` remains unresolved (OB-11). Do not mutate live DNS/tunnel or assume either canonical domain decision from this file.

See [DEPLOYMENT.md](DEPLOYMENT.md) for historical CI/CD notes and [RECOVERY.md](RECOVERY.md) for historical recovery evidence/procedures. The initial automatic deployment note recorded a script-API conflict blocking upload; corrected deploy and HTTPS verification remained outstanding and were not performed in the Phase 1 closeout. The local/supporting runtime, Frappe release channels and recovery/backup tooling are documented under [infrastructure/runtime](../runtime/README.md), [infrastructure/frappe](../frappe/README.md), [release controls](../../docs/operations/RELEASE_CONTROLS.md) and [backup/recovery](../../docs/operations/BACKUP_AND_RECOVERY.md).
