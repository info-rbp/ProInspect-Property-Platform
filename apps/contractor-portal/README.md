# Contractor Portal

Application boundary for `test-contractors.proinspect.systems`. Intended access: authenticated. This manifest is disabled and the hostname serves only a technical foundation until the application is implemented. All modules use the shared design system, the shared app-shell runtime, Keycloak identity integration and the ProInspect Core API. No business functionality or access policy has been implemented.

## Technical shell

- Manifest: `app.json` and `app.config.mjs` (kept in sync by foundation tests).
- Entry point: `src/main.mjs` uses `@proinspect/app-shell` from `packages/` through a relative module import.
- Shared runtime states: loading, ready, empty, error, unauthenticated and forbidden.
- Build output: root `npm run build:apps` emits a static shell under `dist/apps/contractor-portal/index.html`.
- Feature flags and module navigation remain empty and disabled until approved requirements exist.
