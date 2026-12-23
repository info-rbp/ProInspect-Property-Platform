# API and contracts foundation

Status: technical foundations implemented and unit tested statically (acceptance E1/G1 related); no real authentication/authorisation/data store wiring, live API route, Worker integration or business endpoint exists. All feature flags default off. See [FRONTEND_SHELLS.md](FRONTEND_SHELLS.md) for local preview endpoints.

## Source packages

- [packages/contracts/index.mjs](../../packages/contracts/index.mjs) — canonical transport-neutral envelopes, error catalog, request IDs, idempotency key validation, header normalisation, API error class.
- [packages/api-foundation/index.mjs](../../packages/api-foundation/index.mjs) — fetch-compatible API handler factory with injected dependencies plus in-memory rate limiter/idempotency store for tests only.
- [packages/api-client/index.mjs](../../packages/api-client/index.mjs) — shared browser/server client (bearer token kept in memory via injected callback).
- Python equivalents in `services/frappe/proinspect_connect/proinspect_connect/core/contracts.py` for the custom Frappe app.

## Contracts

- `API_VERSION = "v1"`.
- Success envelope: `{ apiVersion, requestId, data, meta }`; error envelope: `{ apiVersion, requestId, error: { code, message, retryable, details? } }`.
- Request IDs: generated with cryptographic random source (`req_` + 32 hex chars) or validated incoming pattern `/^[A-Za-z0-9][A-Za-z0-9._-]{7,127}$/`; invalid IDs rejected; response headers include `x-request-id`.
- Error catalog with HTTP status/retryable: `VALIDATION_FAILED` 400, `UNAUTHENTICATED` 401, `FORBIDDEN` 403, `NOT_FOUND` 404, `METHOD_NOT_ALLOWED` 405, `CONFLICT` 409, `IDEMPOTENCY_CONFLICT` 409, `RATE_LIMITED` 429, `DEPENDENCY_UNAVAILABLE` 503, `INTERNAL_ERROR` 500.
- `validateEnvelope` requires object, version v1, valid requestId, and exactly one of `data` or `error`; error code must be in catalog with non-empty message.
- `normalizeRequestHeaders` lowercases/validates header names and strips `authorization`, `cookie`, `set-cookie`, `x-proinspect-secret` from metadata. No secret values included.
- Error responses use `content-type: application/json; charset=utf-8`, `cache-control: no-store`, `x-content-type-options: nosniff`, `x-request-id`; no stack traces/internal details leaked.
- `ApiError` carries code/status/requestId/retryable/details; `validateEnvelope` and `successEnvelope`/`errorEnvelope` are immutable (`Object.freeze`).

## API foundation handler

`createApiFoundation({ routes, featureFlags, authenticate, authorize, rateLimiter, rateLimitKey, idempotencyStore, auditSink, generateRequestId, maxBodyBytes, now })`:

- All dependencies (auth/authorize/rate limiter/idempotency/audit) must be injected by the runtime; constructor throws if missing. No default auth, no fake identity.
- Route keys must be `METHOD /api/v1/...`; each route declares explicit `access` (`public`, `authenticated`, `staff`) and optional `flag`.
- Feature flags are off unless exactly `true`; disabled flagged routes return `NOT_FOUND` (indistinguishable from absent route). `allowedMethods` respects flags.
- Unknown path → 404 `NOT_FOUND`; known path wrong method → 405 with `allow`; invalid JSON/content-type/body > max bytes (default 1 MiB) → 400 `VALIDATION_FAILED`.
- Non-public routes call `authenticate`; missing/invalid identity → 401 `UNAUTHENTICATED`; rate limit key preferred from identity subject/fallback; exhausted → 429 with `retry-after`; `staff` requires `identity.staff === true`; `authorize(request, identity, route)` must return truthy else 403 `FORBIDDEN`. Public routes also rate-limited.
- Idempotency: `Idempotency-Key` only on mutations; pattern validated; SHA-256 key hash and fingerprint of method/path/body; same key + same fingerprint replays stored response; same key + different body → 409 `IDEMPOTENCY_CONFLICT`; in-progress/completed records stored with TTL (memory store defaults 24h). Handler errors return generic `INTERNAL_ERROR` unless explicitly exposed safe validation/conflict/not-found errors.
- Responses default JSON with no-store/nosniff; handler results must have `{status, body}`; envelopes ensured; audit callback receives requestId/actorRef/method/path/status/outcome/timestamp (no bodies or secrets); audit failures are swallowed in this foundation and should be alerted/closed in production wiring later.
- In-memory rate limiter/idempotency store are single-process test utilities only, not production distributed stores. No route definitions, authentication adapter or Worker binding exist yet in Worker runtime.

Local unit tests `tests/api-foundation.test.mjs` (4 tests) cover request IDs/envelopes/audit, feature hiding and auth/roles, rate limits and malformed bodies, idempotency replay/conflict.

## API client

`createApiClient({ baseUrl, fetchImpl, getAccessToken, timeoutMs, generateRequestId, defaultHeaders })`:

- `request/get/post`; path must start `/` and not `//`, no CR/LF; adds `accept: application/json`, `x-request-id`, default headers lowercased; attaches `Authorization: Bearer` from `getAccessToken` only when `auth` (default true), otherwise removes; credentials `omit`, redirect `error`.
- Body methods (`POST/PUT/PATCH/DELETE`) send JSON `content-type`, optional validated `idempotency-key` (pattern `/^[A-Za-z0-9][A-Za-z0-9._:-]{7,199}$/`).
- Timeout via `AbortController`; timeout/network issues surface code `DEPENDENCY_UNAVAILABLE`/retryable; caller abort throws `AbortError`.
- Response must be JSON object containing `apiVersion`; non-OK or error envelope throws `ApiError` with code/status/requestId/retryable/details; no bodies/secrets logged.
- No real token source/API URL/config is wired; not used by shells yet.

## Custom Frappe app endpoints (candidate build inputs; not yet built/installed)

`services/frappe/proinspect_connect` implements versioned technical API only (owner: ProInspect Connect; not installed in current candidate/site):

| Method/path | Access | Behaviour |
| --- | --- | --- |
| `GET/POST /api/method/proinspect_connect.api.v1.health` | `allow_guest=True` | Liveness envelope: application name, status `ok`, apiVersion `v1`, `businessFeaturesEnabled: False`, `integrations: "not-configured"`; no secrets/tenant/integration detail |
| `proinspect_connect.api.v1.capabilities` | Frappe authenticated (default whitelist) | Known technical flags from `PI Feature Flag`; defaults false; unknown keys ignored/not enabled |
| `POST /api/method/proinspect_connect.api.webhooks.documenso` | `allow_guest=True` but requires valid webhook secret | Verifies Documenso v1 `X-Documenso-Secret` (401 invalid), 256 KiB body cap (413), parse errors 400, unknown events acknowledged/ignored, deduplicates by event_id, persists only hash/metadata in `PI Webhook Event` |

- Versioned technical API modules: `api/v1.py` and `api/webhooks.py`. Feature flags default off: `core.api.v1`, `integrations.keycloak`, `integrations.documenso`. There are no business endpoints or business schemas.
- Technical DocTypes (module `ProInspect Core` in `proinspect_connect`): `PI Feature Flag` (`flag_key`, `enabled`, `description`), `PI Audit Event` (`event_type`, `actor_ref`, `resource_type`, `resource_id`, `request_id`, `outcome`, `metadata_json`, `occurred_at`), `PI Idempotency Record` (`key_hash`, `request_fingerprint`, `status`, `response_status`, `response_body`, `expires_at`), `PI Webhook Event` (`event_id`, `provider`, `event_type`, `envelope_ref`, `payload_sha256`, `status`, `received_at`).
- Hooks: `after_install`/`after_migrate` call `setup.install`; patch `v0_1.ensure_defaults` inserts disabled flags. No credentials in source.
- Frappe API foundation is offline tested only (12 tests total custom app) and not runtime verified: the app is included in candidate build inputs (`sources.lock.json` `localApps`, Containerfile/workflow) but no candidate image has been built/published and no site has it installed (E2/OB-06).

## Rules for future business endpoints

- Require approved requirement identifiers; no invented records/pricing/relationships.
- Enforce object-level authorisation server-side, never client-side; feature flags default off and explicitly enabled by authorised operator only.
- Use narrow authenticated APIs for cross-service integration; no direct cross-database writes.
- Validate idempotency/rate limits/body size; redact sensitive values; persist audit metadata only; never raw payloads/credentials.
- Wire production rate-limit/idempotency stores/audit failure handling with approved operational policy.

## Verification

- `node --test tests/api-foundation.test.mjs`, `tests/integrations.test.mjs` pass locally (part of 36-test suite).
- Python contracts/feature flag/adapters tests pass offline in 12-test custom app suite.
- No live API deployment or Worker integration; G4/OB-11 blocked.
