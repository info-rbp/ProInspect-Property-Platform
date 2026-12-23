# App shell

Shared rendering and state foundation used by all Phase 1 application shells (`index.mjs`). It is dependency-free ESM and does not perform authentication.

- Exports `SHELL_STATES`: `loading`, `ready`, `empty`, `error`, `unauthenticated`, `forbidden`.
- Exports `resolveShellState`, `renderShellDocument` and `mountAppShell`.
- `validateConfig` requires id/name/hostname/access and **rejects configs unless `enabled === false`**.
- Non-public shells resolve to `unauthenticated` without authentication and `forbidden` without authorisation; states never pretend authentication succeeded.
- Renders accessible skip link, header/nav/main/footer landmarks, disabled notice, status/alert roles, inline CSS with focus and reduced-motion handling, and escaped output via `design-system`.
- Mount uses an injected browser `document`; unit tests cover DOM mount without a real browser E2E test (F3 blocked).

See [FRONTEND_SHELLS.md](../../docs/architecture/FRONTEND_SHELLS.md) and tests `tests/foundation.test.mjs`, `tests/shell-runtime.test.mjs`.
