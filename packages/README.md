# Shared packages

Phase 1 technical foundation packages. All are private workspace packages using dependency-free ESM unless noted; no business rules, legacy branding, real authentication or production credentials are included. See [architecture docs](../docs/architecture/ARCHITECTURE.md) and [closeout](../docs/implementation/phase1-closeout-results.md).

| Package | Purpose | Status / notes |
| --- | --- | --- |
| [application-registry](application-registry/README.md) | Frozen application/service host registry | 8 disabled app shells + 4 service hosts; 12 unique test hostnames |
| [app-shell](app-shell/README.md) | Shared rendering/state model for shells | Explicit disabled/unauthenticated/forbidden states; no fake auth |
| [design-system](design-system/README.md) | Tokens, components CSS and escaped HTML helpers | No external assets; production UI framework remains proposed (ADR-011) |
| [contracts](contracts/README.md) | API envelopes, errors, request IDs, header redaction | Unit tested; transport-neutral |
| [api-foundation](api-foundation/README.md) | Core API handler foundation with injected auth/authorisation | Unit tested; not wired into Worker runtime; no default auth |
| [api-client](api-client/README.md) | Shared API client foundation | Unit tested; injected memory token only; not wired to live API |
| [storage](storage/README.md) | Private R2-compatible object interface | Unit tested; not wired into Worker runtime |

The root `core/` workspace remains the minimal Cloudflare Worker foundation. Packages are linked through npm workspaces (`packages/*`) and browser shells import shared modules through relative ESM paths; no React/Vite/TypeScript migration was introduced (ADR-011 remains proposed).
