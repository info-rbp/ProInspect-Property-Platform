# API foundation

Fetch-compatible Core API handler foundation (`index.mjs`). It is a unit-tested technical package, **not wired into the Worker runtime and with no route, authentication provider or production store configured**.

- `createApiFoundation({ routes, featureFlags, authenticate, authorize, rateLimiter, rateLimitKey, idempotencyStore, auditSink, ... })` requires injected dependencies; there is no default authentication or fake identity.
- Routes declare explicit access (`public`, `authenticated`, `staff`) and optional feature flag; flags are off unless exactly `true`, and disabled flagged routes return `NOT_FOUND`.
- Validates JSON content type and body size (1 MiB default), checks auth/roles/`authorize`, rate limits with `retry-after`, enforces idempotency keys on mutations with replay and fingerprint conflict detection, returns canonical envelopes and writes redacted audit metadata via injected sink.
- `createMemoryRateLimiter` and `createMemoryIdempotencyStore` are single-process **test utilities only**, not production distributed stores.
- Feature flags/business endpoints/schemas are absent or disabled. Audit sink failures are swallowed in this foundation; production alerting/fail-closed policy must be wired later.

Contracts/envelopes live in [packages/contracts](../contracts/README.md). See [API_AND_CONTRACTS.md](../../docs/architecture/API_AND_CONTRACTS.md) and `tests/api-foundation.test.mjs`. Live API authentication/authorisation remains blocked (F3/G4).
