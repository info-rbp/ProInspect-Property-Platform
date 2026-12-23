# ProInspect Core

Minimal Cloudflare Worker foundation and shared API/storage boundary. Phase 1 candidate status:

- `core/worker.mjs` is a minimal health-only fetch handler (`/` and `/api/v1/health`, `businessFeaturesEnabled: false`; non-GET 405; unknown 404). It is not wired to authentication, API routes, D1 or R2 runtime services.
- `core/cloudflare.config.ts` derives Worker custom-domain declarations from the shared application registry and binds explicit `DB` (D1) and `DOCUMENTS` (R2) names from non-secret environment values. Existing Cloudflare provisioning is historical external evidence; no live deployment or DNS/tunnel change was performed in closeout.
- Shared contracts, API foundation/client, private storage interface, app shell, design system and registry live in `packages/`. Provider adapter foundations live in `integrations/`.
- Local development uses `scripts/dev.mjs` (loopback-only preview of disabled technical shells, explicitly unauthenticated/not deployed), not a production server. See [FRONTEND_SHELLS.md](../docs/architecture/FRONTEND_SHELLS.md).
- No real authentication, object-level live authorisation, business data/endpoint, audit sink, live storage integration or deployment acceptance exists yet. Feature flags default off; all shells disabled.

See [API_AND_CONTRACTS.md](../docs/architecture/API_AND_CONTRACTS.md), [STORAGE_AND_CLOUDFLARE.md](../docs/architecture/STORAGE_AND_CLOUDFLARE.md), [phase1-closeout-results.md](../docs/implementation/phase1-closeout-results.md) and [OPEN_BLOCKERS_REGISTER.md](../docs/registers/OPEN_BLOCKERS_REGISTER.md).
