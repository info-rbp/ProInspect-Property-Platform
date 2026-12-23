# Migrations

Reviewed, versioned D1 technical migrations live here. Do not create business tables until ownership and requirements are explicitly approved; no business entities, property/tenancy/leasing records, prices or customer data are defined.

## Existing migration

- [0001_platform_foundation.sql](0001_platform_foundation.sql) — Phase 1 technical platform schema (`schema_migrations`, `platform_object_references`, `audit_events`, `idempotency_records`, `feature_flags` with default 0). No business tables.

## Local validation

The Phase 1 migration was applied cleanly to a disposable in-memory SQLite database with:

```bash
sqlite3 :memory: '.read database/migrations/0001_platform_foundation.sql'
```

That check is static/local only. The dedicated remote D1 database was not modified. Before applying any migration to the development database, record a backup/recovery checkpoint, test the migration locally against representative schema, apply only to the dedicated target and verify. Do not delete or create additional D1 databases (Free slots fully allocated). See [../README.md](../README.md) and [../../docs/operations/BACKUP_AND_RECOVERY.md](../../docs/operations/BACKUP_AND_RECOVERY.md).
