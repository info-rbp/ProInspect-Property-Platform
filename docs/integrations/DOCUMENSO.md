# Documenso integration guide

Status: candidate configuration and webhook verification are authored/statically validated (D1–D2); **runtime startup, certificate readiness, administrator/API token, webhook end-to-end and signing lifecycle are blocked** (D3). No signing service was started, no certificate was generated in this closeout, and no document/email was sent.

## Candidate service

- Documenso is the selected electronic signature platform (ADR-006); self-hosted edition capabilities, API/webhook terms and legal execution requirements remain unvalidated (ADR-013).
- Compose profile `signing` in [compose.yaml](../../infrastructure/runtime/compose.yaml) defines service `documenso` under project `proinspect-runtime`.
- Pin: `ghcr.io/documenso/documenso:v2.23.1@sha256:0a3221a7075fd88f029bfb132c1bf863f70cc8b2c2302535b983b6b47eca52c2` (pinned in `.env.example` and `versions.lock.json`; digest resolved from multi-platform manifest metadata; image not pulled/started).
- Dedicated PostgreSQL database/role `proinspect_documenso` created by `database/postgres-init.sh` on an empty data volume (LOGIN, NOSUPERUSER, NOCREATEDB, NOCREATEROLE; PUBLIC `CONNECT` revoked). Live roles not re-verified/mutated.
- No host port published. Internal port 3000; networks `signing` + `frappe`; `mailpit` dependency for captured SMTP; memory limit `1g`; health check `GET /api/health`; `restart: unless-stopped`.
- Environment highlights: `NEXT_PUBLIC_WEBAPP_URL=https://test-sign.proinspect.systems`, internal URL `http://127.0.0.1:3000`, DB URLs against `postgres:5432/proinspect_documenso`, explicit `NEXT_PUBLIC_UPLOAD_TRANSPORT=database`, local signing transport with `cert.p12` path `/opt/documenso/keys/cert.p12`, SMTP to Mailpit (captured, not delivered), and public signup/Google/Microsoft/OIDC sign-in disabled (`NEXT_PUBLIC_DISABLE_* = "true"`).
- Secrets (NextAuth secret, encryption/primary/secondary keys, signing passphrase, SMTP password, webhook secret) come from ignored local `.env`; `.env.example` contains `GENERATE_LOCALLY` placeholders validated by `validate-pins.py`.

## Local synthetic signing certificate

`scripts/init.sh` preserves existing files and, when OpenSSL is available, generates a self-signed synthetic development certificate:

- input passphrase `DOCUMENSO_SIGNING_PASSPHRASE` from local `.env` (generated, minimum 32 chars);
- RSA 2048 self-signed cert with CN `ProInspect Development Signing (SYNTHETIC TEST ONLY)`, valid 365 days;
- exports PKCS#12 `.local/documenso-keys/cert.p12` mode `0600` (subject/key temporary files removed);
- mounted read-only into container at `/opt/documenso/keys`.
- If OpenSSL is unavailable or generation fails, signing stays unavailable rather than fabricating success. Certificate is **development-only**; real signing requires an approved certificate stored outside Git and legal review.

## Webhook verification

Two implementations exist; both are disabled/unconfigured by default and unit tested offline:

- **JavaScript adapter** [integrations/documenso/adapter.mjs](../../integrations/documenso/adapter.mjs):
  - v1 verifies `X-Documenso-Secret` against configured secret (requires expected secret length ≥16, rejects empty/missing) using constant-time hash comparison; parses known v1 events (`DOCUMENT_CREATED`, `DOCUMENT_SENT`, `DOCUMENT_OPENED`, `DOCUMENT_SIGNED`, `DOCUMENT_COMPLETED`, `DOCUMENT_REJECTED`, `DOCUMENT_CANCELLED`, `DOCUMENT_DELETED`, recipient events), ignores unknown events safely, validates envelope identifier.
  - v2 verifies Standard Webhooks `webhookId.timestamp.rawBody` HMAC-SHA256 using base64 `whsec_` secret, `v1` signature entries, constant-time comparison, 300s tolerance.
- **Frappe custom app** [services/frappe/proinspect_connect/.../adapters/documenso.py](../../services/frappe/proinspect_connect/proinspect_connect/adapters/documenso.py) and `api/webhooks.py`:
  - v1 requires configured secret length ≥24; constant-time SHA-256 comparison; unknown events ignored; 256 KiB raw body limit; invalid secret returns 401; invalid payload 400; only deduplication metadata + SHA-256 digest persisted in `PI Webhook Event` (no raw signer payload).
  - Endpoint: `/api/method/proinspect_connect.api.webhooks.documenso` (`allow_guest=True`, POST). Webhook secret must be stored in Frappe private site config key `proinspect_documenso_webhook_secret`, matching local `DOCUMENSO_WEBHOOK_SECRET`. The app is included in candidate build inputs (`sources.lock.json` `localApps`, Containerfile/workflow), but not deployed/configured: no candidate image was built/published and no site has it installed (E2/OB-06).

## Setup and configuration checks (not executed in closeout)

Requires capacity/pass, authorization, initialized `.env`/certificate and pinned images pulled. Commands in Bash from `infrastructure/runtime`:

```bash
bash -c '
  set -euo pipefail
  cd infrastructure/runtime
  bash scripts/setup-documenso.sh --apply
  bash scripts/test-documenso-integration.sh
'
```

- `setup-documenso.sh --apply` refuses without `--apply`, checks readable `.local/documenso-keys/cert.p12`, starts `postgres mailpit documenso` with `--pull never --wait`, calls internal `/api/health` and `/api/certificate-status` (warns if not 200), then prints private operator steps: create initial administrator through private origin (no shared/default admin), configure webhook URL `https://test-frappe.proinspect.systems/api/method/proinspect_connect.api.webhooks.documenso` using local `DOCUMENSO_WEBHOOK_SECRET` without printing, use synthetic documents/recipients only. Full signing lifecycle remains gated.
- `test-documenso-integration.sh` checks health 200, certificate status 200 and not "not found", unauthenticated `/api/v2/envelopes` returns 401/403, and local `DOCUMENSO_WEBHOOK_SECRET` length ≥24. Does not send documents/email. Full signing lifecycle remains blocked.

## Access and hostnames

- Intended test origin: `https://test-sign.proinspect.systems`, currently a placeholder Worker hostname; no tunnel/DNS cutover performed. Use the authorized private route only after Cloudflare/tunnel decisions (OB-11); do not publish port 3000.
- Role/ownership: Documenso owns signing transactions/audit evidence in its own PostgreSQL database; ProInspect Core/Frappe reference envelopes via narrow authenticated APIs; no direct cross-database writes.

## Open blockers

D3 runtime/certificate/admin/API token/webhook/signing lifecycle; licensing ADR-013; canonical domain/hosting/tunnel; capacity; production certificate; candidate image build and site runtime acceptance for the `proinspect_connect` webhook endpoint. See [OPEN_BLOCKERS_REGISTER.md](../registers/OPEN_BLOCKERS_REGISTER.md) and [services/documenso/README.md](../../services/documenso/README.md).
