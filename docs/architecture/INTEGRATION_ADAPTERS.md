# Integration adapter foundations

Status: provider-independent JS and Python adapter foundations implemented and offline unit tested; **all adapters are disabled by default and no live integration is configured** (acceptance D2/E1 static). No external API call, credential or paid provider was used. See [API_AND_CONTRACTS.md](API_AND_CONTRACTS.md) and provider guides in [docs/integrations/](../integrations/README.md).

## JavaScript adapters (`integrations/`)

[index.mjs](../../integrations/index.mjs) exports:

- `IntegrationDisabledError` — thrown when an adapter is called while `enabled !== true`.
- `IntegrationError` — sanitised error type (no raw response body/secret leakage).
- `validateBaseUrl(value, {allowHttpLoopback})` — requires HTTPS URL (HTTP only allowed loopback when explicitly enabled); rejects credentials in URL/unsafe forms.
- `redactObject(value, depth)` — redacts sensitive keys/values for logs (authorization, token, secret, password, cookie, API keys etc.).
- `createJsonAdapter({provider, baseUrl, enabled, fetchImpl, timeoutMs, headers/getHeaders, retries, allowHttpLoopback})` — JSON request wrapper:
  - refuses disabled adapter calls;
  - applies timeout via AbortSignal and bounded retry for transient failures (network/429/5xx) with capped attempts;
  - requires idempotency key for mutating requests (POST/PUT/PATCH/DELETE) and supports correlation/request IDs;
  - redacts secrets and does not expose raw downstream response bodies in errors;
  - injectable `fetchImpl`, headers provider and timeout for tests; no global credential storage.
- `createCorrelationId`, `scrubError`, `fingerprint` helpers.

Provider adapters (injected configuration; no secrets in source):

| Adapter | Exports/operations | Default | Notes |
| --- | --- | --- | --- |
| [Frappe](../../integrations/frappe/adapter.mjs) | `createFrappeAdapter` — `ping` (with site header/token), versioned API requests | Disabled | Uses narrow token/site header; errors redacted; not configured |
| [Keycloak](../../integrations/keycloak/adapter.mjs) | `createKeycloakAdapter` — OIDC discovery validation, userInfo with bearer token; `buildAuthorizationUrl` with S256 PKCE/state/nonce | Disabled | Realm/database/identity not started; no live requests |
| [Documenso](../../integrations/documenso/adapter.mjs) | `createDocumensoAdapter` — `getEnvelope`; `verifyDocumensoWebhookV1`, `verifyDocumensoWebhookV2`, `parseDocumensoWebhookV1` | Disabled | Webhook verification detailed in [DOCUMENSO.md](../integrations/DOCUMENSO.md); no live requests |
| Stripe | — | Not implemented | Candidate interface only; sandbox/approval required before any live use |
| Google Workspace | — | Not implemented | Candidate interface only; no credentials/scope decided |

`integrations/adapter-index.mjs` re-exports index + providers. Unit tests in `tests/integrations.test.mjs` verify disabled operations/unsafe base URLs, idempotency requirement/secret redaction, bounded retries/no body leaks, Frappe ping headers, Keycloak discovery/PKCE URL, Documenso v1/v2 webhook verification and unknown event ignoring.

## Python custom app adapters (`services/frappe/proinspect_connect`)

Included in candidate build inputs (`sources.lock.json` `localApps`) and not built/published/installed on any site. In `proinspect_connect/adapters/`:

- `base.py` — `IntegrationDisabledError`, `IntegrationError`, `JsonAdapter` with:
  - explicit `enabled=False` default; raises disabled error before network call;
  - `validate_base_url` HTTPS requirement (optional loopback allowance);
  - timeout via injected `fetch`/urllib, JSON decode/error scrubbing, secret redaction via `core.contracts.redact`;
  - no credentials from source; headers provider callback supplies token/secret at runtime.
- `keycloak.py` — Keycloak adapter (discovery document validation for issuer/endpoints, userInfo, `build_authorization_url` PKCE S256) disabled by default.
- `documenso.py` — Documenso adapter (`get_envelope` envelope ID validation) and webhook v1/v2 verification/parsing as described in [DOCUMENSO.md](../integrations/DOCUMENSO.md). Disabled by default.
- `core/feature_flags.py` — flags default false (`core.api.v1`, `integrations.keycloak`, `integrations.documenso`).

All 12 offline custom-app tests (`tests/test_foundation.py`) pass on Python 3.15.3 without Frappe site, database or Docker. No integration status is reported as connected; `health` explicitly returns `integrations: "not-configured"`.

## Security and operational rules

- No fake successful integration status; disabled flags/adapters fail closed.
- Secrets stay in ignored local environment/private site config; never in source, arguments, logs or Git. Redaction helpers used; tests verify no credential leaks.
- Mutations require idempotency keys; timeouts/retries bounded; errors sanitised; no raw payload persistence for webhooks.
- Adapters target narrow APIs; no direct cross-database writes; service ownership remains with each authoritative app.
- Real runtime/end-to-end integration tests require the [blocked gates](../registers/OPEN_BLOCKERS_REGISTER.md): Keycloak (C3), Documenso (D3), custom app image inclusion (E2), staging/tunnel/target site and provider approval.
