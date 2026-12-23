import test from "node:test";
import assert from "node:assert/strict";
import { readFile } from "node:fs/promises";
import { applications, services } from "../packages/application-registry/index.mjs";
import { foundationHealth } from "../core/index.mjs";
import { createPreviewServer } from "../scripts/dev.mjs";
import { buildApps } from "../scripts/build-apps.mjs";

test("eight unique, disabled module boundaries with matching manifests and configs", async () => {
  assert.equal(applications.length, 8);
  assert.equal(new Set(applications.map((a) => a.id)).size, 8);
  assert.equal(new Set(applications.map((a) => a.hostname)).size, 8);
  assert.equal(new Set([...applications.map((a) => a.hostname), ...Object.values(services)]).size, 12);
  for (const host of Object.values(services)) assert.match(host, /^test-[a-z]+\.proinspect\.systems$/);
  for (const app of applications) {
    assert.equal(app.enabled, false);
    assert.match(app.hostname, /^test(?:-[a-z]+)?\.proinspect\.systems$/);
    const manifest = JSON.parse(await readFile(new URL("../apps/" + app.id + "/app.json", import.meta.url), "utf8"));
    assert.deepEqual(manifest, app);
    const config = (await import("../apps/" + app.id + "/app.config.mjs")).default;
    for (const key of ["id", "name", "hostname", "access", "enabled"]) {
      assert.equal(config[key], app[key]);
    }
    assert.deepEqual(config.features, []);
    assert.deepEqual(config.navigation, []);
  }
});

test("Contractor Portal boundary is registered with its test hostname", () => {
  const contractor = applications.find((app) => app.id === "contractor-portal");
  assert.ok(contractor);
  assert.equal(contractor.hostname, "test-contractors.proinspect.systems");
  assert.equal(contractor.access, "authenticated");
});

test("health explicitly describes local and unconfigured state", () => {
  assert.equal(foundationHealth().deployed, false);
  assert.equal(foundationHealth().authentication, "not-implemented");
  assert.equal(foundationHealth().integrations, "not-configured");
});

test("local preview routes and explicit disabled application metadata", async (t) => {
  const server = createPreviewServer();
  await new Promise((resolve, reject) => { server.once("error", reject); server.listen(0, "127.0.0.1", resolve); });
  t.after(() => new Promise((resolve) => server.close(resolve)));
  const base = "http://127.0.0.1:" + server.address().port;
  assert.equal((await fetch(base)).status, 200);
  const health = await (await fetch(base + "/api/v1/health")).json();
  assert.deepEqual(health, foundationHealth());
  const registry = await (await fetch(base + "/api/v1/applications")).json();
  assert.equal(registry.length, 8);
  for (const app of registry) {
    assert.equal(app.enabled, false);
    const response = await fetch(base + "/apps/" + app.id);
    assert.equal(response.status, 200);
    const body = await response.text();
    assert.match(body, /Local technical scaffold only/);
    assert.match(body, /data-app-id="[a-z-]+"/);
    assert.match(body, /aria-label="Primary"/);
  }
  assert.equal((await fetch(base + "/unknown")).status, 404);
  assert.equal((await fetch(base + "/api/v1/health", { method: "POST" })).status, 405);
});

test("all eight technical shells build with disabled metadata", async () => {
  const outputs = await buildApps();
  assert.equal(outputs.length, 8);
  for (const output of outputs) {
    const html = await readFile(output.file, "utf8");
    assert.match(html, /Local technical scaffold only/);
    assert.match(html, /data-shell-state="(?:ready|unauthenticated)"/);
    const manifest = JSON.parse(await readFile(new URL("../dist/apps/" + output.id + "/manifest.json", import.meta.url), "utf8"));
    assert.equal(manifest.businessFeaturesEnabled, false);
    assert.match(manifest.checksum, /^[a-f0-9]{64}$/);
  }
});
