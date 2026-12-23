import test from "node:test";
import assert from "node:assert/strict";
import { escapeHtml, nav, notice } from "../packages/design-system/index.mjs";
import { SHELL_STATES, mountAppShell, renderShellDocument, resolveShellState } from "../packages/app-shell/index.mjs";

const app = Object.freeze({
  id: "example-portal",
  name: "Example Portal",
  hostname: "test-example.proinspect.systems",
  access: "authenticated",
  enabled: false,
  navigation: []
});

test("design system escapes untrusted markup", () => {
  assert.equal(escapeHtml('<script>"x"&</script>'), "&lt;script&gt;&quot;x&quot;&amp;&lt;/script&gt;");
  const html = notice({ kind: "error", text: "<unsafe>" });
  assert.match(html, /role="alert"/);
  assert.equal(html.includes("<unsafe>"), false);
  assert.match(nav({ items: [{ href: "/a", label: "A", current: true }] }), /aria-current="page"/);
});

test("shell state enforces unauthenticated and forbidden states without fake auth", () => {
  assert.equal(resolveShellState(app), "unauthenticated");
  assert.equal(resolveShellState(app, { authenticated: true }), "forbidden");
  assert.equal(resolveShellState(app, { authenticated: true, authorised: true }), "ready");
  assert.equal(resolveShellState({ ...app, access: "public" }), "ready");
  assert.throws(() => resolveShellState(app, { requestedState: "login-success" }));
});

test("every shell state renders accessible landmarks and disabled notice", () => {
  for (const state of SHELL_STATES) {
    const html = renderShellDocument(app, { state });
    assert.match(html, /<html lang="en">/);
    assert.match(html, /href="#main-content"/);
    assert.match(html, /<main id="main-content"/);
    assert.match(html, /aria-label="Primary"/);
    assert.match(html, /Technical shell only/);
    assert.match(html, /Feature availability/);
    assert.match(html, /Business features: /);
    assert.match(html, new RegExp(`Shell state: ${state}`));
    assert.equal(html.includes("<script>"), false);
  }
});

test("enabled shells are rejected until business implementation is approved", () => {
  assert.throws(() => renderShellDocument({ ...app, enabled: true }), /must remain disabled/);
});

test("DOM mount writes the selected shell state", () => {
  const calls = [];
  const fakeDocument = {
    documentElement: {},
    open: () => calls.push("open"),
    write: (html) => calls.push(html),
    close: () => calls.push("close")
  };
  const result = mountAppShell({ ...app, access: "public" }, { document: fakeDocument, state: "empty" });
  assert.equal(result.state, "empty");
  assert.equal(calls[0], "open");
  assert.match(calls[1], /Shell state: empty/);
});

test("app config imports are valid browser modules without side effects", async () => {
  const module = await import("../apps/contractor-portal/app.config.mjs");
  assert.equal(module.default.id, "contractor-portal");
  assert.equal(module.default.enabled, false);
});
