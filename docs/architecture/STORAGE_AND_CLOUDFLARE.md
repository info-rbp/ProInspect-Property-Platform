# Storage, D1 and Cloudflare architecture

Status: private storage interface and D1 technical migration are implemented and statically tested (G1–G2); existing Cloudflare provisioning is historical external evidence (G3); **live Worker deployment, DNS/tunnel cutover and independent backup verification are blocked** (G4). No Cloudflare/DNS/tunnel resource was mutated and no remote D1 migration or R2 operation was performed during the 2026-12-23 closeout.

## Authority and ownership

| Store | Owner | Contents | Notes |
| --- | --- | --- | --- |
| Cloudflare D1 (`DB`) | ProInspect Core | Platform config, object references, technical audit/idempotency/feature flags | Dedicated development DB; Free 10-slot allowance fully allocated; no business schema yet |
| Cloudflare R2 documents bucket (`DOCUMENTS`) | Owning application recorded by `owner_system` | Private document bytes | Metadata reference in D1 `platform_object_references`; no public URLs; bucket private |
| Cloudflare R2 backups bucket | Operator backup process | Independent encrypted restic/export copies | Intentional separate bucket **not bound** to application Worker |
| MariaDB (`proinspect-runtime`) | Frappe site | Frappe/ERPNext/HRMS/CRM/Helpdesk/Insights/Telephony data and future ProInspect Connect tables | Backups via logical dump; preserve volume `proinspect-frappe_sites` |
| PostgreSQL `proinspect_keycloak` | Keycloak | Identity/realm runtime data | Dedicated role; PUBLIC connect revoked |
| PostgreSQL `proinspect_documenso` | Documenso | Signing transaction state | Dedicated role; PUBLIC connect revoked |
| Frappe sites volume | Frappe site | Site config, private files, Flow state/secrets/sessions | Never copy live DB directory; use native backups |

One authoritative owner per record; no direct cross-database writes; integrations through narrow authenticated APIs. Detailed property/tenancy/service entity ownership is unapproved (ADR-012).

## Existing provisioned Cloudflare state (historical evidence, not re-verified)

- Single development Worker `proinspect-property-platform`; dedicated D1 bound as `DB`; private Standard R2 documents bucket bound as `DOCUMENTS`; separate private Standard R2 backups bucket not bound to Worker; provisioned in Oceania where applicable.
- D1 read-only SQL health query succeeded previously; D1 Time Travel bookmark retrieval verified and SQL export completed 2026-12-22; independent export copy through the available API connection was not completed/verified.
- Existing Cloudflare Worker deployment had an earlier script-API conflict; corrected deploy/HTTPS verification remained outstanding in earlier evidence. No deploy or dry-run was run in this closeout.
- Hostname/routing: [core/cloudflare.config.ts](../../core/cloudflare.config.ts) attaches Worker domains from the application registry (12 candidate hosts); prior Cloudflare documentation/evidence lists 11 hosts (without `test-contractors.proinspect.systems`). Supporting service hostnames are placeholders until software installation; no live route change for contractor host or service cutover was made (OB-11/OB-16).
- Canonical domain discrepancy `proinspect.system` vs `proinspect.systems` remains unresolved. Do not change live DNS/tunnel or assume final domain.
- Cloudflare deployment/workflow docs: [infrastructure/cloudflare/README.md](../../infrastructure/cloudflare/README.md), [DEPLOYMENT.md](../../infrastructure/cloudflare/DEPLOYMENT.md), [RECOVERY.md](../../infrastructure/cloudflare/RECOVERY.md). R2 Standard free usage is account-wide and not guaranteed cost-free beyond monthly allowances; monitor consumption, no paid upgrades/pruning without approval.

## Private object storage interface

[packages/storage/index.mjs](../../packages/storage/index.mjs) exports `createPrivateObjectStore` and `createMemoryBucket` (test only). It wraps an injected R2-compatible binding (`put`, `get`, `head`, `delete`, `list`) and exposes no public URLs, signed URLs, ACL changes or bucket credentials.

### Validation guarantees

- Keys must be strings 3–512 chars, not start/end with `/`, no `//`, `..` or `\`; each slash-separated segment must match `^[a-z0-9][a-z0-9._-]{0,127}$`.
- Store requires positive integer `maxBytes` and optional `allowedContentTypes` array; body may be string, `Uint8Array` or `ArrayBuffer`; oversize rejected (`RangeError`).
- Content type validated against basic `type/subtype` pattern and optional allow-list.
- Classification only `private` or `confidential`.
- SHA-256 computed over bytes; optional `expectedSha256` must match; returned frozen metadata includes key/size/sha256/contentType/classification.
- Overwrite refused by default by checking `bucket.head(key)` unless `overwrite: true`; metadata names validated `^[a-z0-9_-]{1,40}$`, values strings <=256 chars with no CR/LF; custom metadata records `sha256`/`classification`.
- `get(key)` returns object or null (caller retrieves bytes via binding object); `head(key)` returns frozen metadata; `remove(key)` throws unless `{confirm: true}` explicitly passed; `list({prefix,limit,cursor})` validates prefix (trailing slash normalised), limit integer 1..1000, returns frozen objects, `truncated` and cursor only when truncated.
- No method exposes CRUD URLs, public buckets or credential strings; tests assert absence of public URL/credential surface.
- `createMemoryBucket` is deterministic in-memory binding for unit tests only; not production storage.
- **Not wired into Worker runtime**; no R2 object put/get/list/delete was executed against live Cloudflare in this closeout. Future API must enforce server-side authorisation and object ownership before calling storage.

## D1 technical foundation migration

[database/migrations/0001_platform_foundation.sql](../../database/migrations/0001_platform_foundation.sql) creates only technical platform tables (no property/tenancy/financial/customer business entities):

| Table | Purpose / constraints |
| --- | --- |
| `schema_migrations` | Version PK + applied_at; inserts `0001_platform_foundation` |
| `platform_object_references` | Metadata for private R2 objects: unique `object_key`, `owner_system` CHECK `core`/`frappe`/`documenso`, classification private/confidential, content_type, positive byte_size, 64-char sha256, created_by_ref, nullable deleted_at; index owner/created_at |
| `audit_events` | Technical append-only audit metadata: request_id, actor_ref, action, resource_type/id, outcome allowed/denied/failed, metadata_json; indexes request_id/created_at; metadata must be redacted before insert |
| `idempotency_records` | Server-side idempotency ledger: key hash PK, fingerprint, status in_progress/completed/failed, response status/body, expires_at; created_at |
| `feature_flags` | Technical flags key PK, `enabled INTEGER NOT NULL DEFAULT 0 CHECK (enabled IN (0,1))`, updated_at, updated_by_ref |

Migration applied successfully to disposable in-memory SQLite during closeout. It has **not** been applied to the dedicated remote D1 database. Apply only after a backup checkpoint/maintenance decision; do not create additional D1 databases (Free slots allocated) or delete existing resources.

## Cloudflare Worker and preview

- [core/worker.mjs](../../core/worker.mjs) remains a minimal health-only fetch handler for `/` and `/api/v1/health` returning foundation status `businessFeaturesEnabled:false`, 405 for non-GET, 404 otherwise; no auth/API/storage bindings wired yet.
- `core/cloudflare.config.ts` binds explicit `DB` (D1 ID/name from non-secret env) and `DOCUMENTS` (R2 bucket name) with `cf/config`; local preview server is separate loopback-only Node server (see [FRONTEND_SHELLS.md](FRONTEND_SHELLS.md)).
- Existing Worker tests verify non-sensitive health and 404/405; no live deployment performed.

## Backup and recovery boundaries

See [BACKUP_AND_RECOVERY.md](../operations/BACKUP_AND_RECOVERY.md). D1 Time Travel plus explicit SQL export; R2 private document copy via scoped read-only credentials; native Frappe backup; logical MariaDB/PostgreSQL dumps; separate encrypted restic copy; local snapshots plaintext. Remote copy credentials, D1 export and restore sign-off remain missing (H4/OB-10).

## Open blockers

G4/OB-11/OB-16: live Cloudflare/DNS/tunnel cutover, canonical domain discrepancy, provider/hosting selection, contractor hostname routing, independent R2 document backup verification, live Worker deploy/HTTPS verification. See [OPEN_BLOCKERS_REGISTER.md](../registers/OPEN_BLOCKERS_REGISTER.md).
