import { createHash, createHmac, timingSafeEqual } from "node:crypto";
import { createJsonAdapter } from "../index.mjs";

function secureEquals(left, right) {
  const a = createHash("sha256").update(String(left)).digest();
  const b = createHash("sha256").update(String(right)).digest();
  return timingSafeEqual(a, b);
}

/**
 * Verify Documenso v1 webhooks. The sender supplies the configured shared
 * secret in X-Documenso-Secret. Requests without a configured secret are rejected.
 */
export function verifyDocumensoWebhookV1({ expectedSecret, providedSecret }) {
  if (typeof expectedSecret !== "string" || expectedSecret.length < 16) return false;
  if (typeof providedSecret !== "string" || providedSecret.length === 0) return false;
  return secureEquals(expectedSecret, providedSecret);
}

/**
 * Verify Documenso v2 (Standard Webhooks) HMAC-SHA256 signatures over the raw body.
 * Header values are passed explicitly so the adapter stays framework independent.
 */
export function verifyDocumensoWebhookV2({
  secret,
  rawBody,
  webhookId,
  timestamp,
  signatureHeader,
  toleranceSeconds = 300,
  nowSeconds = Math.floor(Date.now() / 1000)
}) {
  if (typeof secret !== "string" || !secret.startsWith("whsec_") || secret.length <= 10) return false;
  if (typeof rawBody !== "string" || typeof webhookId !== "string" || !webhookId) return false;
  if (!Number.isInteger(Number(timestamp)) || !Number.isFinite(Number(timestamp))) return false;
  if (Math.abs(nowSeconds - Number(timestamp)) > toleranceSeconds) return false;
  if (typeof signatureHeader !== "string" || !signatureHeader.trim()) return false;
  let key;
  try {
    key = Buffer.from(secret.slice("whsec_".length), "base64");
  } catch {
    return false;
  }
  if (!key.length) return false;
  const signed = `${webhookId}.${timestamp}.${rawBody}`;
  const expected = createHmac("sha256", key).update(signed).digest("base64");
  for (const entry of signatureHeader.trim().split(/\s+/)) {
    const [version, signature] = entry.split(",", 2);
    if (version !== "v1" || !signature) continue;
    if (secureEquals(signature, expected)) return true;
  }
  return false;
}

const KNOWN_V1_EVENTS = new Set([
  "DOCUMENT_CREATED", "DOCUMENT_SENT", "DOCUMENT_OPENED", "DOCUMENT_SIGNED",
  "DOCUMENT_COMPLETED", "DOCUMENT_REJECTED", "DOCUMENT_CANCELLED", "DOCUMENT_DELETED",
  "DOCUMENT_RECIPIENT_COMPLETED", "DOCUMENT_RECIPIENT_REJECTED",
  "DOCUMENT_RECIPIENT_SIGNED", "DOCUMENT_RECIPIENT_OPENED"
]);

export function parseDocumensoWebhookV1(rawBody) {
  let payload;
  try { payload = JSON.parse(rawBody); } catch { throw new TypeError("Invalid webhook JSON"); }
  if (!payload || typeof payload !== "object" || typeof payload.event !== "string") {
    throw new TypeError("Webhook event missing");
  }
  if (!KNOWN_V1_EVENTS.has(payload.event)) {
    // Documenso may add events; unknown events must be acknowledged and ignored safely.
    return Object.freeze({ ignored: true, event: payload.event });
  }
  const data = payload.payload;
  if (!data || typeof data !== "object") throw new TypeError("Webhook payload missing");
  const envelopeId = typeof data.envelopeId === "string"
    ? data.envelopeId
    : typeof data.id === "number" || typeof data.id === "string" ? String(data.id) : null;
  if (!envelopeId) throw new TypeError("Webhook envelope identifier missing");
  return Object.freeze({
    ignored: false,
    event: payload.event,
    envelopeId,
    externalId: typeof data.externalId === "string" ? data.externalId : null,
    status: typeof data.status === "string" ? data.status : null,
    createdAt: typeof payload.createdAt === "string" ? payload.createdAt : null
  });
}

export function createDocumensoAdapter({
  baseUrl,
  apiToken,
  enabled = false,
  fetchImpl = globalThis.fetch,
  timeoutMs = 10_000
} = {}) {
  const adapter = createJsonAdapter({
    provider: "documenso",
    baseUrl,
    enabled,
    fetchImpl,
    timeoutMs,
    allowHttpLoopback: true,
    getHeaders: async () => {
      if (!apiToken) throw new Error("Documenso API token is not configured");
      return { authorization: "Bearer " + apiToken };
    }
  });

  return Object.freeze({
    provider: "documenso",
    async getEnvelope(envelopeId, { signal } = {}) {
      if (!/^[A-Za-z0-9_-]{1,128}$/.test(envelopeId)) throw new TypeError("Invalid envelope identifier");
      const response = await adapter.request("/api/v2/envelopes/" + encodeURIComponent(envelopeId), { signal });
      return response.data;
    },
    verifyWebhookV1: verifyDocumensoWebhookV1,
    verifyWebhookV2: verifyDocumensoWebhookV2,
    parseWebhookV1: parseDocumensoWebhookV1
  });
}
