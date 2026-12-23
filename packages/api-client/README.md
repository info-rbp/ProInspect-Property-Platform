# Shared API client

Shared client foundation (`index.mjs`) for calling the ProInspect Core API:

- `createApiClient({ baseUrl, fetchImpl, getAccessToken, timeoutMs, generateRequestId, defaultHeaders })` with `request/get/post`.
- Injects bearer tokens in memory via callback only; never stores credentials in source or logs, uses `credentials: omit`, `redirect: error`, validates paths/idempotency keys, applies timeouts/abort, parses canonical envelopes and throws sanitised `ApiError`.
- No live API URL, token source, authentication provider or UI wiring is configured; the shells do not call a live API. No direct browser database access.

Unit tested in `tests/api-foundation.test.mjs` / integration-related tests as applicable. See [API_AND_CONTRACTS.md](../../docs/architecture/API_AND_CONTRACTS.md). Live authentication remains blocked (F3/G4).
