# Platform database

Cloudflare D1 is the platform store for the single development environment. A dedicated new remote database was provisioned on 2026-12-22 and bound as DB. A read-only SQL health query succeeded; no business schema or legacy records have been imported. The Free allowance of ten databases is fully allocated; do not create another database or delete an existing resource without approval.

Keep forward migrations, integrity tests, ownership decisions and restore procedures here. Apply migrations only against the dedicated target. No private exports, customer data, credentials or live identifiers may be committed to this public repository. See infrastructure/cloudflare/RECOVERY.md for recovery evidence and procedures.
