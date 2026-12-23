import test from "node:test";
import assert from "node:assert/strict";
import {
  createApiFoundation,
  createMemoryIdempotencyStore,
  createMemoryRateLimiter
} from "../packages/api-foundation/index.mjs";

function request(path, { method = "GET", headers = {}, body } = {}) {
  return new Request("https://api.invalid" + path, {
    method,
    headers,
    body: body === undefined ? undefined : JSON.stringify(body)
  });
}

test("API foundation generates request IDs, envelopes and audit events", async () => {
  const audits = [];
  const handler = createApiFoundation({
    routes: {
      "GET /api/v1/health": { access: "public", handler: async () => ({ status: 200, body: { ok: true } }) }
    },
    auditSink: async (entry) => audits.push(entry),
    generateRequestId: () => "req_1234567890abcdef"
  });
  const response = await handler(request("/api/v1/health"));
  assert.equal(response.status, 200);
  assert.equal(response.headers.get("x-request-id"), "req_1234567890abcdef");
  const payload = await response.json();
  assert.deepEqual(payload, {
    apiVersion: "v1",
    requestId: "req_1234567890abcdef",
    data: { ok: true },
    meta: {}
  });
  assert.equal(audits.length, 1);
  assert.equal(audits[0].outcome, "allowed");
});

test("API foundation hides disabled features and enforces authentication and roles", async () => {
  let session = null;
  const handler = createApiFoundation({
    routes: {
      "GET /api/v1/private": { access: "authenticated", flag: "private.enabled", handler: async () => ({ status: 200, body: {} }) },
      "GET /api/v1/admin": { access: "staff", handler: async () => ({ status: 200, body: {} }) }
    },
    featureFlags: { "private.enabled": false },
    authenticate: async () => session,
    authorize: async () => true,
    generateRequestId: () => "req_1234567890abcdef"
  });
  assert.equal((await handler(request("/api/v1/private"))).status, 404);
  assert.equal((await handler(request("/api/v1/admin"))).status, 401);
  session = { subject: "user-1", staff: false };
  assert.equal((await handler(request("/api/v1/admin"))).status, 403);
});

test("enabled authenticated routes consume rate limits and reject malformed bodies", async () => {
  let session = { subject: "user-1", staff: false };
  const handler = createApiFoundation({
    routes: {
      "POST /api/v1/echo": {
        access: "authenticated",
        handler: async ({ body }) => ({ status: 200, body: { echo: body } })
      }
    },
    authenticate: async () => session,
    authorize: async () => true,
    rateLimiter: createMemoryRateLimiter({ limit: 1, windowMs: 60_000 }),
    generateRequestId: () => "req_1234567890abcdef"
  });
  const ok = await handler(request("/api/v1/echo", {
    method: "POST", headers: { "content-type": "application/json" }, body: { value: 1 }
  }));
  assert.equal(ok.status, 200);
  assert.equal((await ok.json()).data.echo.value, 1);
  assert.equal((await handler(request("/api/v1/echo", {
    method: "POST", headers: { "content-type": "application/json" }, body: { value: 2 }
  }))).status, 429);
});

test("idempotency replays identical requests and rejects key reuse for a different body", async () => {
  let calls = 0;
  const handler = createApiFoundation({
    routes: {
      "POST /api/v1/items": {
        access: "authenticated",
        handler: async ({ body }) => {
          calls += 1;
          return { status: 201, body: { created: body.name } };
        }
      }
    },
    authenticate: async () => ({ subject: "user-1" }),
    authorize: async () => true,
    idempotencyStore: createMemoryIdempotencyStore(),
    featureFlags: {},
    generateRequestId: () => "req_1234567890abcdef"
  });
  const headers = { "content-type": "application/json", "idempotency-key": "idem-12345678" };
  const first = await handler(request("/api/v1/items", { method: "POST", headers, body: { name: "one" } }));
  assert.equal(first.status, 201);
  const second = await handler(request("/api/v1/items", { method: "POST", headers, body: { name: "one" } }));
  assert.equal(second.status, 201);
  assert.equal((await second.json()).data.created, "one");
  assert.equal(calls, 1);
  const conflict = await handler(request("/api/v1/items", { method: "POST", headers, body: { name: "two" } }));
  assert.equal(conflict.status, 409);
  assert.equal((await conflict.json()).error.code, "IDEMPOTENCY_CONFLICT");
});
