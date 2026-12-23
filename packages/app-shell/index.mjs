import { escapeHtml, nav, notice, statusBadge } from "../design-system/index.mjs";

export const SHELL_STATES = Object.freeze([
  "loading",
  "ready",
  "empty",
  "error",
  "unauthenticated",
  "forbidden"
]);

const STATE_COPY = Object.freeze({
  loading: { title: "Loading", message: "Loading the application shell.", role: "status" },
  ready: { title: "Application shell", message: "The application shell is ready. Business features remain disabled until separately approved and implemented.", role: "status" },
  empty: { title: "Nothing to show", message: "There are no enabled modules or records for this shell.", role: "status" },
  error: { title: "Unable to load", message: "The application shell could not load its configuration. Try again later.", role: "alert" },
  unauthenticated: { title: "Sign in required", message: "Authentication has not been configured or completed. No protected content is shown.", role: "status" },
  forbidden: { title: "Access denied", message: "Your session is not authorised for this application shell.", role: "alert" }
});

function validateConfig(config) {
  if (!config || typeof config !== "object") throw new TypeError("Application configuration required");
  for (const key of ["id", "name", "hostname", "access"]) {
    if (typeof config[key] !== "string" || !config[key].trim()) {
      throw new TypeError("Missing application configuration: " + key);
    }
  }
  if (config.enabled !== false) {
    throw new Error("Application shells must remain disabled in Phase 1");
  }
  if (!Array.isArray(config.navigation || [])) throw new TypeError("Navigation must be an array");
}

export function resolveShellState(config, { authenticated = false, authorised = false, requestedState } = {}) {
  if (requestedState !== undefined) {
    if (!SHELL_STATES.includes(requestedState)) throw new TypeError("Unknown shell state");
    return requestedState;
  }
  if (config.access !== "public" && !authenticated) return "unauthenticated";
  if (config.access !== "public" && !authorised) return "forbidden";
  return "ready";
}

export function renderShellDocument(config, {
  state = "ready",
  requestPath = "/",
  title,
  includeStyles = true
} = {}) {
  validateConfig(config);
  if (!SHELL_STATES.includes(state)) throw new TypeError("Unknown shell state");
  const copy = STATE_COPY[state];
  const pageTitle = `${config.name} · ProInspect`;
  const items = (config.navigation || []).map((entry) => ({
    ...entry,
    current: entry.href === requestPath
  }));
  const navMarkup = items.length > 0
    ? nav({ items })
    : `<nav class="pi-shell__nav" aria-label="Primary"><p class="pi-muted">No modules are enabled.</p></nav>`;
  const status = notice({
    kind: state === "error" || state === "forbidden" ? "error" : "info",
    text: "Technical shell only. No authentication or business functionality is enabled."
  });
  const disabledBadge = `<span class="pi-status pi-status--neutral">Business features: disabled</span>`;
  const availability = `<section class="pi-card" aria-labelledby="availability-heading"><h2 id="availability-heading">Feature availability</h2><ul><li>Business features: ${statusBadge({ label: "Disabled", tone: "neutral" })}</li><li>Authentication: ${statusBadge({ label: "Not configured", tone: "neutral" })}</li><li>Core API: ${statusBadge({ label: "Health endpoint /api/v1/health", tone: "info" })}</li></ul></section>`;
  const styles = includeStyles
    ? `<style>:root{--pi-color-bg:#f7f8fa;--pi-color-surface:#fff;--pi-color-text:#17212b;--pi-color-muted:#4d5b69;--pi-color-border:#c8d1db;--pi-color-accent:#14532d;--pi-color-accent-text:#fff;--pi-color-danger:#991b1b;--pi-space-2:.5rem;--pi-space-3:.75rem;--pi-space-4:1rem;--pi-space-6:1.5rem}body{margin:0;font-family:system-ui,sans-serif;background:var(--pi-color-bg);color:var(--pi-color-text)}.pi-shell{min-height:100vh;display:grid;grid-template-rows:auto 1fr auto}.pi-shell__header,.pi-shell__footer{background:var(--pi-color-surface);border-bottom:1px solid var(--pi-color-border)}.pi-shell__inner{width:min(100% - 2rem,72rem);margin:auto;padding:1rem 0}.pi-skip-link{position:absolute;top:-4rem;left:1rem}.pi-skip-link:focus{top:1rem}.pi-shell__nav ul{display:flex;flex-wrap:wrap;gap:.5rem;list-style:none;padding:0}.pi-shell__nav a{display:inline-flex;min-height:2.75rem;align-items:center;padding:.5rem 1rem;border:1px solid var(--pi-color-border);border-radius:.375rem;color:inherit}.pi-card{background:var(--pi-color-surface);border:1px solid var(--pi-color-border);border-radius:.375rem;padding:1.5rem}.pi-notice{border-left:4px solid var(--pi-color-accent);padding:.75rem 1rem;background:var(--pi-color-surface)}.pi-muted{color:var(--pi-color-muted)}.pi-status{display:inline-block;padding:.125rem .5rem;border:1px solid var(--pi-color-border);border-radius:999px;font-size:.875rem}:focus-visible{outline:3px solid #1d4ed8;outline-offset:2px}@media (prefers-reduced-motion:reduce){*{animation-duration:.001ms!important;transition-duration:.001ms!important}}</style>`
    : "";
  return `<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<meta name="referrer" content="no-referrer">
<title>${escapeHtml(pageTitle)}</title>
${styles}
</head>
<body>
<a class="pi-skip-link" href="#main-content">Skip to main content</a>
<div class="pi-shell" data-app-id="${escapeHtml(config.id)}" data-shell-state="${escapeHtml(state)}">
  <header class="pi-shell__header">
    <div class="pi-shell__inner">
      <p class="pi-shell__brand">${escapeHtml(config.name)} ${disabledBadge}</p>
      ${navMarkup}
    </div>
  </header>
  <main id="main-content" class="pi-shell__inner" tabindex="-1">
    ${status}
    <section class="pi-card" aria-labelledby="shell-heading">
      <h1 id="shell-heading">${escapeHtml(title || copy.title)}</h1>
      <p>${escapeHtml(copy.message)}</p>
      <p class="pi-muted">Boundary: ${escapeHtml(config.id)} · Hostname: ${escapeHtml(config.hostname)} · Intended access: ${escapeHtml(config.access)} (not enforced in this technical shell).</p>
      <p class="pi-state" role="${copy.role}">Shell state: ${escapeHtml(state)}</p>
    </section>
    ${availability}
  </main>
  <footer class="pi-shell__footer">
    <div class="pi-shell__inner"><p class="pi-muted">ProInspect Property Platform · Phase 1 technical foundation</p></div>
  </footer>
</div>
</body>
</html>`;
}

/** Minimal DOM mount used by browser entrypoints. Does not perform authentication. */
export function mountAppShell(config, { document: doc = globalThis.document, state, requestPath, authenticated, authorised } = {}) {
  if (!doc || typeof doc.documentElement !== "object") throw new TypeError("Browser document required");
  const resolved = resolveShellState(config, { authenticated, authorised, requestedState: state });
  doc.open();
  doc.write(renderShellDocument(config, { state: resolved, requestPath }));
  doc.close();
  return { state: resolved };
}
