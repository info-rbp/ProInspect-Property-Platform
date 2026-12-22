import test from "node:test";
import assert from "node:assert/strict";
import worker from "../core/worker.mjs";

test("Worker exposes only a non-sensitive foundation health response", async () => {
  for (const path of ["/", "/api/v1/health"]) {
    const response = await worker.fetch(new Request("https://example.invalid" + path));
    assert.equal(response.status, 200);
    assert.equal(response.headers.get("cache-control"), "no-store");
    assert.deepEqual(await response.json(), {
      application: "ProInspect Property Platform",
      status: "ok",
      phase: "foundation",
      businessFeaturesEnabled: false
    });
  }
});

test("Worker rejects unsupported paths and methods", async () => {
  assert.equal((await worker.fetch(new Request("https://example.invalid/private"))).status, 404);
  const response = await worker.fetch(new Request("https://example.invalid/api/v1/health", { method: "POST" }));
  assert.equal(response.status, 405);
  assert.equal(response.headers.get("allow"), "GET");
});
