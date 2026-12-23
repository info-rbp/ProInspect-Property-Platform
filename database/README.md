# Platform database

Cloudflare D1 is the platform store for the single development environment. A dedicated new remote database was provisioned on 2026-12-22 and bound as `DB`; read-only SQL health verification succeeded historically. The Free allowance of ten databases is fully allocated; do not create another database, delete or mutate an existing resource without approval. No business schema or legacy records have been imported.

## Candidate technical foundation

[migrations/0001_platform_foundation.sql](migrations/0001_platform_foundation.sql) defines technical platform-only tables:

- `schema_migrations` — migration version tracking;
- `platform_object_references` — metadata for private R2 objects (one owner system, checksum, classification, no bytes/public URLs);
- `audit_events` — technical append-only audit metadata;
- `idempotency_records` — server-side idempotency ledger;
- `feature_flags` — technical flags with default `enabled = 0`.

The migration was applied successfully to disposable in-memory SQLite during the 2026-12-23 closeout (G2 statically validated). **It has not been applied to the dedicated remote D1 database**; apply only after a recovery checkpoint/maintenance decision recorded in [../docs/operations/DEPLOYMENT_SEQUENCE.md](../docs/operations/DEPLOYMENT_SEQUENCE.md). Keep forward migrations, integrity tests, ownership decisions and restore procedures here. No private exports, customer data, credentials or live identifiers may be committed to this public repository.

See [STORAGE_AND_CLOUDFLARE.md](../docs/architecture/STORAGE_AND_CLOUDFLARE.md), [../infrastructure/cloudflare/RECOVERY.md](../infrastructure/cloudflare/RECOVERY.md) and [OPEN_BLOCKERS_REGISTER.md](../docs/registers/OPEN_BLOCKERS_REGISTER.md).
