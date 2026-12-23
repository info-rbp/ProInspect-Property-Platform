# Private object storage

Private R2-compatible object store interface (`index.mjs`) with validation, checksum and metadata safeguards. It is unit tested and **not wired into the Worker runtime**; no live R2 operation was performed in the 2026-12-23 closeout.

- Exports `createPrivateObjectStore` and `createMemoryBucket` (in-memory test binding only).
- Wraps an injected R2-compatible binding (`put`, `get`, `head`, `delete`, `list`) and exposes no public URLs, signed URLs, ACL operations or bucket credentials.
- Validates keys against traversal/absolute paths/backslashes/empty segments; enforces positive max size and optional allowed content types; computes SHA-256; refuses overwrite unless explicitly allowed; requires explicit confirmation for deletion; validates custom metadata; restricts classification to `private`/`confidential`.
- D1 stores metadata references only; R2 stores bytes; one owner system is recorded. Application-level server-side authorisation and object ownership checks must wrap this interface when wired to the API.

See [STORAGE_AND_CLOUDFLARE.md](../../docs/architecture/STORAGE_AND_CLOUDFLARE.md), `database/migrations/0001_platform_foundation.sql` and `tests/storage.test.mjs`. Live R2/backup verification remains blocked (G4/H4).
