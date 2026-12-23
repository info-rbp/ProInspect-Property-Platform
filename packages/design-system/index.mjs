// Dependency-free accessible markup helpers. Callers must not pass unescaped user HTML.
export function escapeHtml(value) {
  return String(value ?? "")
    .replaceAll("&", "&amp;")
    .replaceAll("<", "&lt;")
    .replaceAll(">", "&gt;")
    .replaceAll('"', "&quot;")
    .replaceAll("'", "&#39;");
}

export function skipLink({ target = "main-content", label = "Skip to main content" } = {}) {
  return `<a class="pi-skip-link" href="#${escapeHtml(target)}">${escapeHtml(label)}</a>`;
}

export function button({ label, variant = "default", type = "button", disabled = false } = {}) {
  if (!label) throw new TypeError("Button label required");
  const kind = variant === "primary" ? " pi-button--primary" : "";
  return `<button type="${escapeHtml(type)}" class="pi-button${kind}"${disabled ? " disabled" : ""}>${escapeHtml(label)}</button>`;
}

export function notice({ kind = "info", text } = {}) {
  if (!text) throw new TypeError("Notice text required");
  const modifier = ["warning", "error"].includes(kind) ? ` pi-notice--${kind}` : "";
  return `<div class="pi-notice${modifier}" role="${kind === "error" ? "alert" : "status"}">${escapeHtml(text)}</div>`;
}

export function card({ title, body = "" } = {}) {
  if (!title) throw new TypeError("Card title required");
  return `<section class="pi-card" aria-labelledby="card-${escapeHtml(slug(title))}"><h2 id="card-${escapeHtml(slug(title))}">${escapeHtml(title)}</h2>${body}</section>`;
}

export function nav({ label = "Primary", items = [] } = {}) {
  const links = items.map((item) => {
    if (!item || !item.href || !item.label) throw new TypeError("Navigation item requires href and label");
    return `<li><a href="${escapeHtml(item.href)}"${item.current ? ' aria-current="page"' : ""}>${escapeHtml(item.label)}</a></li>`;
  }).join("");
  return `<nav class="pi-shell__nav" aria-label="${escapeHtml(label)}"><ul>${links}</ul></nav>`;
}

export function statusBadge({ label, tone = "neutral" } = {}) {
  if (!label) throw new TypeError("Badge label required");
  return `<span class="pi-status pi-status--${escapeHtml(tone)}">${escapeHtml(label)}</span>`;
}

function slug(value) {
  return String(value).toLowerCase().replace(/[^a-z0-9]+/g, "-").replace(/^-|-$/g, "").slice(0, 60);
}
