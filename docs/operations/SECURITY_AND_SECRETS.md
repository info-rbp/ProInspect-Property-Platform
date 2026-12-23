# Security and secrets

Status: controls authored and statically/unit tested; no live runtime security test, penetration test, credential rotation, secret-manager integration or production signing setup was performed during the 2026-12-23 closeout. This document supplements [SECURITY.md](../../SECURITY.md) and [AGENTS.md](../../AGENTS.md).

## Non-negotiable rules

- This repository is public. Never commit real secrets, credentials, private keys, signing certificates, tunnel tokens, database dumps, user data, identity realm exports containing credentials, private business requirements or customer documents.
- Use synthetic data only. No fake successful authentication or integration status.
- Feature flags default off; all shells remain disabled with empty navigation/features.
- Object-level authorisation must be enforced server-side; client-side checks are never sufficient.
- Do not print secret values (`.env`, `.local/`, tokens, passwords, exported realm data). Do not place secrets in command arguments where process listings/history can capture them.
- If a credential is exposed, stop, revoke/rotate it first, preserve private diagnostics and follow [CHANGE_AND_INCIDENT_MANAGEMENT.md](CHANGE_AND_INCIDENT_MANAGEMENT.md). Deleting a Git file or changing repository visibility is not remediation.

## Private credential handling

| Path | Contents | Control |
| --- | --- | --- |
| `infrastructure/runtime/.env` | Local database/admin/Keycloak/Documenso/webhook secrets generated with `secrets.token_hex(32)` | Gitignored; created `0600`; `init.sh` preserves existing values; `validate-pins.py` enforces `.env.example` placeholders only |
| `infrastructure/runtime/.local/` | Private operator state: `frappe.env`, `tunnel.env`, `backup.env`, `app-backup-paths.txt`, `documenso-keys/`, `keycloak-*.env`, `image-digests.tsv`, backups/logs/restore | Gitignored; directory `0700`; files `0600`; never print/commit |
| `.local/documenso-keys/cert.p12` | Synthetic self-signed local development signing certificate (when OpenSSL generation is run) | Local only, mode `0600`, mount read-only into container; **not valid for real signing**; production certificate requires separate approval and storage outside Git |
| `.local/keycloak-frappe-client.env` | Generated confidential Frappe OIDC client secret | Created only by explicit `setup-keycloak.sh --apply`; read by SSO setup; sent to backend via stdin |
| `.local/keycloak-test-user.env` | Synthetic fixture username/password | Created only by explicit `--with-test-fixtures`; password generated with `secrets.token_urlsafe(32)`; no real users |
| Local backup snapshots `.local/backups/snapshot-*` | MariaDB/PostgreSQL dumps, optional realm export (`--users skip`), manifests | Plaintext local unless host disk encrypted; mode `0700`; remote mode uses encrypted restic; never upload raw dumps to Git/public storage |
| `.local/backup.env` | restic/rclone/R2/D1 export settings | Ignored private trusted shell file; never printed; required settings fail closed |

Secret placeholders in `.env.example` remain `GENERATE_LOCALLY`; `validate-pins.py` rejects replaced placeholder values and validates immutable image pins, opt-in identity/signing profiles, no published DB/identity/signing ports, and realm client restrictions. `init.sh` generates missing local credentials without overwriting existing ones.

## Release, CI and supply-chain controls

- Workflow default permissions: `contents: read`.
- Candidate job requires `packages: write` only for its combined build/test/publish runner; GHCR login occurs only after disposable site acceptance; publishes only immutable `sha-<GITHUB_SHA>` and refuses overwrite; never modifies `16-dev`.
- Accept job (`frappe-accepted`) has `packages: read`; approve job (`frappe-approved`) has `packages: write` and promotes an existing digest without rebuild.
- `actions/checkout`, `actions/setup-node` and `actions/upload-artifact` are pinned to immutable commit SHAs with version comments; `persist-credentials: false`.
- Protected environment reviewer/branch settings are external GitHub configuration and remain unverified (OB-01).
- Build logs retained 3 days; candidate/accepted/approved evidence artifacts 30/90/90 days respectively.
- No privileged self-hosted runner; acceptance uses disposable hosted runners with random project/credentials/volumes/network and no published ports; cleanup targets only the disposable project.
- Existing shared build credential with another Worker is a known gap; dedicated least-privilege credential is outstanding (OB-15).

## Identity and authentication controls (candidate, not runtime-tested)

- **Keycloak realm (`realm-proinspect.json`)**: registration disabled, username editing/reset password disabled, brute-force protection on, password policy `length(12) and notUsername`, short access token lifespan 300s, refresh rotation with reuse 0, events disabled, `proinspect-web` public authorization-code client with S256 PKCE, no implicit/direct grants/service accounts, redirect/web origins limited to eight `https://test-*.proinspect.systems` hosts, no committed secrets.
- **Frappe SSO**: `configure-frappe-sso.sh` requires `--apply --site`, reads local confidential client secret and sends JSON to backend over stdin; `setup/sso.py` uses native `Social Login Key` with Keycloak provider, HTTPS validation, `sign_ups = Deny`; not applied to any site.
- **Synthetic token tests**: `setup-keycloak.sh --apply --with-test-fixtures` creates only synthetic user/client fixtures locally; `test-keycloak-integration.sh` checks discovery, unauthenticated rejection, invalid credentials, direct-grant denial on `proinspect-web`, and a synthetic `proinspect-test` token with technical `platform-user` role. It never prints tokens/passwords. Scripts not executed in closeout (OB-04). The `platform-user` role conveys no application authorisation by itself.
- **No fake auth**: shells render `unauthenticated`/`forbidden` states without pretending success; API foundation requires injected `authenticate`/`authorize` and denies unless authorised. Real authentication is not wired to any portal yet (OB-12).

## API, integration and webhook security

- Canonical API envelopes include `requestId`, `apiVersion: v1`, `data` or `error`; response headers set `cache-control: no-store`, `x-content-type-options: nosniff`; request headers strip `authorization`, `cookie`, `set-cookie`, `x-proinspect-secret` from normalised metadata.
- API foundation rate-limits authenticated/public traffic, validates JSON content type/size (1 MiB default), enforces idempotency keys on mutations with request fingerprint conflict detection, rejects invalid keys, and emits redacted audit metadata via injected sink. Audit sink failure is swallowed to avoid leaking details; production policy must alert/fail closed appropriately. Do not wire memory limiter/idempotency stores to production.
- API client keeps bearer token only via injected memory callback, disables credentials/redirects, validates paths/idempotency keys, applies timeout/abort, never logs bodies/credentials; not connected to a live API.
- Integration adapters (`integrations/` and ProInspect Connect) are disabled by default (`IntegrationDisabledError`/`IntegrationError`), validate base URLs (HTTPS except explicitly allowed loopback), require idempotency keys for mutations, bound retries/timeouts, redact secrets and avoid returning raw response bodies.
- Documenso webhooks: v1 shared-secret verification (`X-Documenso-Secret`) uses constant-time SHA-256 digest comparison; v2 Standard Webhooks HMAC-SHA256 verifies `webhookId.timestamp.rawBody` with 300s tolerance and `whsec_` base64 key; unknown events are acknowledged/ignored; Frappe endpoint caps raw body at 256 KiB, returns 401 on invalid secret, 400 on invalid payload, and stores only deduplication metadata/SHA-256 digest, never raw signer payload. Configure shared secret in Frappe private site config, not source.
- Keycloak adapter validates discovery fields and builds authorization URLs with S256 PKCE; Documenso/Frappe adapters retrieve/envelope/ping through narrow APIs only. No direct cross-database writes.
- Stripe and Google Workspace remain unimplemented interfaces; no credentials configured.

## Storage and backup security

- `packages/storage` private object store interface validates keys (no traversal/absolute/backslash), computes SHA-256, enforces max size/content types, refuses overwrite unless explicit, requires explicit confirmation for deletion, restricts classifications to `private`/`confidential`, and exposes no public/signed URLs or bucket credentials. It is not wired into the Worker runtime yet.
- D1 metadata holds only platform references/technical tables; R2 holds bytes; backup bucket is separate and not bound to the application Worker.
- Backup manifest verification rejects symlinks, missing/extra files, path traversal, duplicate paths, absolute paths and checksum mismatches. Remote mode requires restic/rclone/R2/D1 token settings and fails closed.
- Local snapshots are plaintext; rely on encrypted host storage/approved retention and preserve an independent encrypted copy. D1 signed export URLs must not be committed/logged.

## Known security gaps and honest limits

- Capacity gate fails; Keycloak/Documenso runtime, live backup/restore and candidate acceptance are not executed.
- No dedicated least-privilege Cloudflare build credential; existing one is shared with another Worker.
- No production Keycloak/Documenso/domain deployment; local self-signed certificate only; no real identities.
- No secret manager/vault; local file permissions and host security are the boundary. Docker administrator access is equivalent to host privilege.
- Targeted secret-marker scan in the acceptance script is not an exhaustive secret history scan or substitute for GitHub push protection/secret scanning.
- No browser E2E/authentication or object-level authorisation tests on real endpoints yet; business authorisation rules are not approved.
- Local Node 24 was used for tests while target is Node 22; validate in CI before release.

See [OPERATIONS_AND_MONITORING.md](OPERATIONS_AND_MONITORING.md), [BACKUP_AND_RECOVERY.md](BACKUP_AND_RECOVERY.md), [RELEASE_CONTROLS.md](RELEASE_CONTROLS.md) and [CHANGE_AND_INCIDENT_MANAGEMENT.md](CHANGE_AND_INCIDENT_MANAGEMENT.md).
