# Shared contracts

Transport-neutral API contracts and helpers for ProInspect Core (`index.mjs`):

- API version `v1`, immutable success/error envelopes and error catalog with HTTP status/retryability.
- Request ID generation/validation/requiring, idempotency key validation, request header normalisation that strips/redacts sensitive headers.
- `ApiError`, envelope validation and safe JSON error responses with `request-id`, `no-store` and `nosniff` headers.
- Unit tested by `tests/api-foundation.test.mjs` and `tests/integrations.test.mjs`. Python equivalents exist in the staged `proinspect_connect` app.

No business schemas, property records, prices or secrets are defined here. See [API_AND_CONTRACTS.md](../../docs/architecture/API_AND_CONTRACTS.md).
