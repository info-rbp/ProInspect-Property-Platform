# Development recovery

> **Status note (2026-12-23):** Historical recovery evidence only. No live backup, D1 export, restore, R2 copy or Worker rollback was executed during the Phase 1 closeout. Current local backup/restore tooling and blockers are in [BACKUP_AND_RECOVERY.md](../../docs/operations/BACKUP_AND_RECOVERY.md) and [OPEN_BLOCKERS_REGISTER.md](../../docs/registers/OPEN_BLOCKERS_REGISTER.md).

## Provisioned
- D1 Time Travel bookmark retrieval verified and SQL export completed on 2026-12-22. Workers Free provides seven days of Time Travel, subject to current plan limits. See https://developers.cloudflare.com/d1/reference/time-travel/ and https://developers.cloudflare.com/d1/platform/limits/.
- A dedicated Standard R2 backup destination was created; its managed public domain is disabled and it has no custom domains. It is not a binding of the public-facing Worker. The signed SQL export download could not be copied through the available Cloudflare API connection; an independent stored copy has not yet been verified.

## Before migration or release
1. Record Git commit, Worker version, and D1 recovery bookmark in a private operator log. Export D1 SQL using the authorised dashboard/API and save the actual export in the private backup bucket; verify checksum and successful retrieval. Do not commit backup data or signed URLs.
2. Maintain a manifest of private document object keys and checksums; copy required objects to the backup destination using an authorised narrowly scoped operator. Verify the copy before relying on it. No backup credentials in application source.
3. Keep backup volume and requests within account-wide R2 Standard allowances; review storage consumption before copying and prune only with approval.

## Restore
Use Worker version rollback only for code; it does not roll back D1 or R2. Prefer a local disposable SQLite/emulated D1 restoration test of the export, and verify document checksums. For remote D1 Time Travel restore, obtain explicit approval, stop writes, checkpoint current state, restore the selected bookmark, verify data and reopen writes. Do not perform destructive restore as an availability test. Verify R2 recovery by restoring a synthetic test object. Recovery automation, retained independent backup copy and end-to-end restore evidence remain outstanding. No real records or files currently required for migration.
