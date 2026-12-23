# Integration adapters

Phase 1 provider adapter foundations are implemented and offline unit tested. **All adapters are disabled by default and no live integration is configured, started or remotely called.** `integrations/index.mjs` and `integrations/adapter-index.mjs` export shared guards/utilities and provider adapters.

| Provider | Adapter | Status |
| --- | --- | --- |
| Frappe | `integrations/frappe/adapter.mjs` | Ping/API request wrapper, disabled by default |
| Keycloak | `integrations/keycloak/adapter.mjs` | OIDC discovery, userInfo and S256 PKCE authorization URL builder; disabled by default |
| Documenso | `integrations/documenso/adapter.mjs` | Envelope lookup, v1 secret and v2 Standard Webhooks HMAC verification/parsing; disabled by default |
| Stripe | — | Interface/planning only; not implemented; no credentials |
| Google Workspace | — | Interface/planning only; not implemented; no credentials |

Shared guards enforce HTTPS base URLs (HTTP loopback only when explicitly allowed), require idempotency keys for mutations, bound timeouts/retries, redact secrets, avoid leaking downstream response bodies and reject calls while disabled. Python equivalents for Keycloak/Documenso live in the staged custom app `services/frappe/proinspect_connect/proinspect_connect/adapters/`.

Tests: `tests/integrations.test.mjs` (part of the 36-test `npm test` suite) and custom-app offline tests. Architecture detail: [INTEGRATION_ADAPTERS.md](../docs/architecture/INTEGRATION_ADAPTERS.md). Provider setup guides are in [docs/integrations/](../docs/integrations/README.md). Live integration tests remain blocked by capacity/credentials/runtime gates in [OPEN_BLOCKERS_REGISTER.md](../docs/registers/OPEN_BLOCKERS_REGISTER.md).
