# Cloudflare development infrastructure

One dedicated Worker, D1 database, private Standard R2 documents bucket and private Standard R2 backup bucket, provisioned in Oceania where applicable. Both application storage bindings (DB and DOCUMENTS) were verified; the backup bucket is intentionally not exposed to the application Worker. No separate remote environments are required.

## Routing

All hostnames are managed by the application registry and declared in core/cloudflare.config.ts. Cloudflare custom domains are attached to the new Worker. Supporting-service addresses serve placeholders until their runtime is installed.

- test.proinspect.systems
- test-admin.proinspect.systems
- test-clients.proinspect.systems
- test-tenants.proinspect.systems
- test-leasing.proinspect.systems
- test-bookings.proinspect.systems
- test-onboarding.proinspect.systems
- test-api.proinspect.systems
- test-auth.proinspect.systems
- test-frappe.proinspect.systems
- test-sign.proinspect.systems

See DEPLOYMENT.md for CI/CD and RECOVERY.md for recovery. The first automatic build passed compilation and dry run, but script API conflict prevented upload. Corrected deploy and HTTPS verification required. D1 Free has ten slots allocated; no additional database requested. R2 Standard free usage is shared across the account, not guaranteed cost-free beyond monthly allowances. No existing live DNS or legacy storage was changed.
