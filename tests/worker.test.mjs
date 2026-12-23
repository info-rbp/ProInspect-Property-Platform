import test from "node:test";
import assert from "node:assert/strict";
import worker from "../core/worker.mjs";
import { applications } from "../packages/application-registry/index.mjs";
import { INTEGRATIONS, FEATURE_FLAGS } from "../core/api.mjs";

const api = (path, init) => worker.fetch(new Request("https://test-api.proinspect.systems" + path, init));

test("Worker health uses the versioned API envelope and reports no business features", async () => {
  const response = await api("/api/v1/health");
  assert.equal(response.status, 200);
  assert.equal(response.headers.get("cache-control"), "no-store");
  assert.equal(response.headers.get("x-content-type-options"), "nosniff");
  assert.equal(response.headers.get("content-security-policy").includes("default-src 'none'"), true);
  const body = await response.json();
  assert.equal(body.apiVersion, "v1");
  assert.match(body.requestId, /^req_/);
  assert.equal(body.data.businessFeaturesEnabled, false);
  assert.equal(body.data.authentication, "not-configured");
});

test("Worker serves the registry and reports every integration as not connected", async () => {
  const apps = (await (await api("/api/v1/applications")).json()).data;
  assert.equal(apps.length, 8);
  for (const app of apps) assert.equal(app.enabled, false);
  const integrations = (await (await api("/api/v1/integrations")).json()).data;
  assert.equal(integrations.length, INTEGRATIONS.length);
  for (const item of integrations) assert.equal(item.state, "not-connected");
  assert.deepEqual((await (await api("/api/v1/features")).json()).data, FEATURE_FLAGS);
});

test("protected API routes fail closed without an identity provider", async () => {
  const response = await api("/api/v1/session");
  assert.equal(response.status, 401);
  const body = await response.json();
  assert.equal(body.error.code, "UNAUTHENTICATED");
  assert.equal(JSON.stringify(body).includes("stack"), false);
});

test("unknown API routes and methods return enveloped errors", async () => {
  const missing = await api("/api/v1/nope");
  assert.equal(missing.status, 404);
  assert.equal((await missing.json()).error.code, "NOT_FOUND");
  const post = await api("/api/v1/health", { method: "POST" });
  assert.equal(post.status, 405);
  assert.equal(post.headers.get("allow"), "GET");
});

test("API CORS is limited to registered application origins", async () => {
  const allowed = "https://" + applications[0].hostname;
  const ok = await worker.fetch(new Request("https://test-api.proinspect.systems/api/v1/health", { headers: { origin: allowed } }));
  assert.equal(ok.headers.get("access-control-allow-origin"), allowed);
  assert.equal(ok.headers.get("vary"), "Origin");
  const hostile = await worker.fetch(new Request("https://test-api.proinspect.systems/api/v1/health", { headers: { origin: "https://evil.example" } }));
  assert.equal(hostile.headers.get("access-control-allow-origin"), null);
  const preflight = await worker.fetch(new Request("https://test-api.proinspect.systems/api/v1/health", { method: "OPTIONS", headers: { origin: allowed } }));
  assert.equal(preflight.status, 204);
  assert.equal(preflight.headers.get("access-control-allow-methods"), "GET");
});

test("each registered hostname serves its technical shell with the correct identity", async () => {
  for (const app of applications) {
    const response = await worker.fetch(new Request("https://" + app.hostname + "/"));
    assert.equal(response.status, 200);
    assert.equal(response.headers.get("cache-control"), "no-store");
    const html = await response.text();
    assert.match(html, new RegExp(`data-app-id="${app.id}"`));
    assert.match(html, /Feature availability/);
    assert.equal(html.includes("<script>"), false);
  }
});

test("Worker rejects unregistered hosts, unsupported paths and non-GET shell requests", async () => {
  assert.equal((await worker.fetch(new Request("https://example.invalid/private"))).status, 404);
  assert.equal((await worker.fetch(new Request("https://example.invalid/", { method: "POST" }))).status, 405);
  assert.equal((await worker.fetch(new Request("https://test.proinspect.systems/", { method: "PUT" }))).status, 405);
});
