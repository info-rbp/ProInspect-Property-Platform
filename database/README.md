# Platform database

Cloudflare D1 is the selected platform store. A dedicated new remote database was provisioned on 2026-12-22 and bound to the Worker as `DB`. A read-only SQL health query succeeded; no business schema or legacy records have been imported.

The remote database is reserved for the intended platform environment. The documented Free allowance of ten databases is now fully allocated. Development must use local emulation; remote staging needs an approved isolated resource and capacity decision.

Keep forward migrations, integrity tests, ownership decisions and restore procedures here. Apply migrations only against the explicitly approved target. No production exports, business seeds or live identifiers may be committed to this public repository. Database runtime integration, migrations and recovery testing are outstanding.
