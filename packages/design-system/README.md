# Shared design system

Technical Phase 1 visual/HTML foundation only:

- `tokens.css` and `components.css` — dependency-free CSS variables/components; no external fonts, assets, legacy branding or business UI.
- `index.mjs` — safe escaping and layout helper exports (`escapeHtml`, navigation/notice helpers used by the shared app shell).
- No production UI framework or dependency selection has been approved; ADR-011 (TypeScript/React/Vite/etc.) remains **proposed**, not implemented here.
- Tested by `tests/shell-runtime.test.mjs` and used by the eight disabled technical shells. See [FRONTEND_SHELLS.md](../../docs/architecture/FRONTEND_SHELLS.md).
