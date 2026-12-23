import test from "node:test";
import assert from "node:assert/strict";
import { createHmac } from "node:crypto";
import {
  IntegrationDisabledError,
  createJsonAdapter,
  redactObject,
  validateBaseUrl
} from "../integrations/index.mjs";
import { createFrappeAdapter } from "../integrations/frappe/adapter.mjs";
import { buildAuthorizationUrl, createKeycloakAdapter } from "../integrations/keycloak/adapter.mjs";
import {
  createDocumensoAdapter,
  parseDocumensoWebhookV1,
  verifyDocumensoWebhookV1,
  verifyDocumensoWebhookV2
} from "../integrations/documenso/adapter.mjs";

test("adapters refuse disabled operations and unsafe base URLs", async () => {
  const adapter = createJsonAdapter({ provider: "example", baseUrl: "https://example.invalid", enabled: false });
  await assert.rejects(() => adapter.request("/v1/test"), IntegrationDisabledError);
  assert.throws(() => validateBaseUrl("http://example.invalid"), /HTTPS/);
  assert.throws(() => validateBaseUrl("https://user:pass@example.invalid"), /Credentials/);
  assert.equal(validateBaseUrl("http://127.0.0.1:8080", { allowHttpLoopback: true }), "http://127.0.0.1:8080");
});

test("mutating adapter calls require idempotency and redact secrets", async () => {
  let calls = 0;
  const adapter = createJsonAdapter({
    provider: "example",
    baseUrl: "https://example.invalid",
    enabled: true,
    maxAttempts: 2,
    retryDelayMs: 0,
    async fetchImpl() {
      calls += 1;
      return new Response(JSON.stringify({ ok: true }), { status: 200 });
    }
  });
  await assert.rejects(() => adapter.request("/v1/mutate", { method: "POST", body: {} }), /idempotency/);
  const result = await adapter.request("/v1/mutate", { method: "POST", body: {}, idempotencyKey: "idem-12345678" });
  assert.deepEqual(result.data, { ok: true });
  assert.equal(calls, 1);
  assert.deepEqual(redactObject({ token: "x", nested: { password: "y", safe: 1 } }), {
    token: "[redacted]", nested: { password: "[redacted]", safe: 1 }
  });
});

test("adapter retries transient failures with bounded attempts and never leaks response bodies", async () => {
  let calls = 0;
  const adapter = createJsonAdapter({
    provider: "example",
    baseUrl: "https://example.invalid",
    enabled: true,
    maxAttempts: 2,
    retryDelayMs: 0,
    async fetchImpl() {
      calls += 1;
      return new Response("{\"secret\":\"do-not-expose\"}", { status: 503 });
    }
  });
  await assert.rejects(
    () => adapter.request("/v1/read"),
    (error) => error.message.includes("503") && !error.message.includes("do-not-expose")
  );
  assert.equal(calls, 2);
});

test("Frappe adapter pings with site header and token", async () => {
  let seen;
  const frappe = createFrappeAdapter({
    baseUrl: "http://127.0.0.1:8081",
    site: "test-frappe.proinspect.systems",
    apiKey: "key",
    apiSecret: "secret",
    enabled: true,
    fetchImpl: async (url, options) => {
      seen = { url, options };
      return new Response(JSON.stringify({ message: "pong" }), { status: 200 });
    }
  });
  assert.equal(await frappe.ping(), true);
  assert.equal(seen.options.headers.host, "test-frappe.proinspect.systems");
  assert.equal(seen.options.headers.authorization, "token key:secret");
});

test("Keycloak adapter consumes OIDC discovery and builds S256 authorization URLs", async () => {
  const discovery = {
    issuer: "https://test-auth.proinspect.systems/realms/proinspect",
    authorization_endpoint: "https://test-auth.proinspect.systems/realms/proinspect/protocol/openid-connect/auth",
    token_endpoint: "https://test-auth.proinspect.systems/realms/proinspect/protocol/openid-connect/token"
  };
  const keycloak = createKeycloakAdapter({
    baseUrl: "https://test-auth.proinspect.systems",
    enabled: true,
    fetchImpl: async (url) => {
      assert.match(url, /\/realms\/proinspect\/\.well-known\/openid-configuration$/);
      return new Response(JSON.stringify(discovery), { status: 200 });
    }
  });
  assert.deepEqual(await keycloak.discovery(), discovery);
  const url = new URL(buildAuthorizationUrl({
    authorizationEndpoint: discovery.authorization_endpoint,
    clientId: "proinspect-web",
    redirectUri: "https://test-admin.proinspect.systems/auth/callback",
    state: "state-value",
    nonce: "nonce-value",
    codeChallenge: "challenge"
  }));
  assert.equal(url.searchParams.get("code_challenge_method"), "S256");
  assert.equal(url.searchParams.get("response_type"), "code");
  assert.throws(() => buildAuthorizationUrl({
    authorizationEndpoint: discovery.authorization_endpoint,
    clientId: "x", redirectUri: "https://x.invalid", state: "s", codeChallenge: "c", codeChallengeMethod: "plain"
  }), /S256/);
});

test("Documenso webhook v1 secret verification and payload parsing reject forgery and ignore unknown events", () => {
  const secret = "synthetic-webhook-secret-value";
  assert.equal(verifyDocumensoWebhookV1({ expectedSecret: secret, providedSecret: secret }), true);
  assert.equal(verifyDocumensoWebhookV1({ expectedSecret: secret, providedSecret: secret + "x" }), false);
  assert.equal(verifyDocumensoWebhookV1({ expectedSecret: "short", providedSecret: "short" }), false);
  const parsed = parseDocumensoWebhookV1(JSON.stringify({
    event: "DOCUMENT_COMPLETED",
    payload: { id: 123, envelopeId: "envelope_abcdefghijklmnop", status: "COMPLETED" },
    createdAt: "2026-12-23T00:00:00.000Z"
  }));
  assert.equal(parsed.envelopeId, "envelope_abcdefghijklmnop");
  assert.equal(parsed.event, "DOCUMENT_COMPLETED");
  assert.equal(parseDocumensoWebhookV1(JSON.stringify({ event: "FUTURE_EVENT", payload: {} })).ignored, true);
  assert.throws(() => parseDocumensoWebhookV1("{}"), /event missing/);
});

test("Documenso webhook v2 verifies Standard Webhooks HMAC signatures", () => {
  const key = Buffer.from("0123456789abcdef0123456789abcdef");
  const secret = "whsec_" + key.toString("base64");
  const rawBody = JSON.stringify({ id: "evt_1", type: "recipient.external_2fa_requested", data: { envelopeId: "envelope_test" } });
  const timestamp = 1_790_000_000;
  const expected = createHmac("sha256", key).update(`evt_1.${timestamp}.${rawBody}`).digest("base64");
  assert.equal(verifyDocumensoWebhookV2({
    secret, rawBody, webhookId: "evt_1", timestamp, signatureHeader: "v1,invalid v1," + expected, nowSeconds: timestamp
  }), true);
  assert.equal(verifyDocumensoWebhookV2({
    secret, rawBody, webhookId: "evt_1", timestamp, signatureHeader: "v1," + expected, nowSeconds: timestamp + 301
  }), false);
  assert.equal(verifyDocumensoWebhookV2({
    secret, rawBody: rawBody + " ", webhookId: "evt_1", timestamp, signatureHeader: "v1," + expected, nowSeconds: timestamp
  }), false);
  const adapter = createDocumensoAdapter({ baseUrl: "https://test-sign.proinspect.systems" });
  assert.equal(adapter.provider, "documenso");
});
