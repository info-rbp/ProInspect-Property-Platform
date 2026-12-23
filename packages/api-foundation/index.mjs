// Framework-independent Core API foundation: canonical envelopes, request IDs,
// authentication/authorization hooks, explicit feature flags, rate limiting,
// idempotency and audit callbacks. All options must be injected by the runtime.

import {
  errorEnvelope,
  createRequestId,
  isIdempotencyKey,
  successEnvelope
} from "../contracts/index.mjs";

const DEFAULT_MAX_BODY_BYTES = 1024 * 1024;

export function createMemoryRateLimiter({ limit = 60, windowMs = 60_000, now = () => Date.now() } = {}) {
  if (!Number.isInteger(limit) || limit < 1 || !Number.isInteger(windowMs) || windowMs < 1) {
    throw new TypeError("Invalid rate limit configuration");
  }
  const buckets = new Map();
  return {
    async consume(key) {
      const current = now();
      const entry = buckets.get(key);
      if (!entry || entry.resetAt <= current) {
        buckets.set(key, { count: 1, resetAt: current + windowMs });
        return { allowed: true, remaining: limit - 1, resetAt: current + windowMs };
      }
      entry.count += 1;
      if (entry.count > limit) {
        return { allowed: false, remaining: 0, resetAt: entry.resetAt };
      }
      return { allowed: true, remaining: limit - entry.count, resetAt: entry.resetAt };
    }
  };
}

export function createMemoryIdempotencyStore({ ttlMs = 24 * 60 * 60 * 1000, now = () => Date.now() } = {}) {
  const records = new Map();
  return {
    async get(keyHash) {
      const record = records.get(keyHash);
      if (!record) return null;
      if (record.expiresAt <= now()) {
        records.delete(keyHash);
        return null;
      }
      return record;
    },
    async put(keyHash, record) {
      records.set(keyHash, { ...record, expiresAt: now() + ttlMs });
    }
  };
}

function jsonResponse(status, body, headers = {}) {
  return new Response(JSON.stringify(body), {
    status,
    headers: {
      "content-type": "application/json; charset=utf-8",
      "cache-control": "no-store",
      "x-content-type-options": "nosniff",
      ...headers
    }
  });
}

function headerRequestId(request) {
  return request.headers.get("x-request-id") || undefined;
}

async function fingerprint(value) {
  const bytes = new TextEncoder().encode(JSON.stringify(value ?? null));
  const digest = await globalThis.crypto.subtle.digest("SHA-256", bytes);
  return Array.from(new Uint8Array(digest), (byte) => byte.toString(16).padStart(2, "0")).join("");
}

/**
 * Create a fetch-compatible API handler.
 * Routes: { [method + " " + path]: { access, flag, handler } }
 * Feature flags default to false: any route referencing a non-true flag is hidden.
 */
export function createApiFoundation({
  routes = {},
  featureFlags = {},
  authenticate = async () => null,
  authorize = async () => false,
  rateLimiter = createMemoryRateLimiter(),
  rateLimitKey = (request, identity) => identity?.subject || request.headers.get("cf-connecting-ip") || "anonymous",
  idempotencyStore = createMemoryIdempotencyStore(),
  auditSink = async () => {},
  generateRequestId = createRequestId,
  maxBodyBytes = DEFAULT_MAX_BODY_BYTES,
  now = () => Date.now()
} = {}) {
  if (typeof authenticate !== "function" || typeof authorize !== "function") throw new TypeError("Auth hooks required");
  if (typeof auditSink !== "function") throw new TypeError("Audit sink required");
  const normalizedRoutes = new Map();
  for (const [key, route] of Object.entries(routes)) {
    const [method, path] = key.split(" ");
    if (!method || !path || !path.startsWith("/api/v1/") || typeof route?.handler !== "function") {
      throw new TypeError("Invalid API route definition: " + key);
    }
    if (!["public", "authenticated", "staff"].includes(route.access)) {
      throw new TypeError("Route must declare explicit access: " + key);
    }
    normalizedRoutes.set(`${method.toUpperCase()} ${path}`, { ...route, method: method.toUpperCase(), path });
  }

  async function emitAudit(record) {
    try {
      await auditSink(Object.freeze(record));
    } catch {
      // Audit sink failures must not leak details to callers. Production wiring
      // should fail closed or alert according to the approved operational policy.
    }
  }

  return async function handle(request) {
    const url = new URL(request.url);
    const requestId = headerRequestId(request) || generateRequestId();
    const method = request.method.toUpperCase();
    let identity = null;
    let outcomeStatus = 500;
    let outcome = "failed";
    const respond = (status, body, headers) => {
      outcomeStatus = status;
      return jsonResponse(status, body, { "x-request-id": requestId, ...headers });
    };
    const fail = (code, message, details, extraHeaders) => {
      const envelope = errorEnvelope({ code, message, requestId, details });
      outcome = code === "INTERNAL_ERROR" || code === "DEPENDENCY_UNAVAILABLE" ? "failed" : "denied";
      return respond(envelope ? errorStatus(code) : 500, envelope, extraHeaders);
    };

    try {
      const route = normalizedRoutes.get(`${method} ${url.pathname}`);
      if (!route) {
        const pathExists = [...normalizedRoutes.values()].some((entry) => entry.path === url.pathname);
        return fail(pathExists ? "METHOD_NOT_ALLOWED" : "NOT_FOUND", pathExists ? "Method not allowed" : "Not found",
          undefined, pathExists ? { allow: allowedMethods(url.pathname) } : undefined);
      }
      if (route.flag && featureFlags[route.flag] !== true) {
        // Disabled features are indistinguishable from absent routes.
        return fail("NOT_FOUND", "Not found");
      }

      if (route.access !== "public") {
        identity = await authenticate(request);
        if (!identity || typeof identity !== "object") return fail("UNAUTHENTICATED", "Authentication required");
        const personalisedKey = rateLimitKey(request, identity);
        const allowed = await rateLimiter.consume(personalisedKey);
        if (!allowed.allowed) {
          return fail("RATE_LIMITED", "Too many requests", undefined, {
            "retry-after": String(Math.max(1, Math.ceil((allowed.resetAt - now()) / 1000)))
          });
        }
        if (route.access === "staff" && identity.staff !== true) return fail("FORBIDDEN", "Insufficient access");
        if (!(await authorize(request, identity, route))) return fail("FORBIDDEN", "Insufficient access");
      } else {
        const allowed = await rateLimiter.consume(rateLimitKey(request, null));
        if (!allowed.allowed) return fail("RATE_LIMITED", "Too many requests");
      }

      let body;
      if (["POST", "PUT", "PATCH"].includes(method)) {
        const contentType = request.headers.get("content-type") || "";
        if (!contentType.toLowerCase().startsWith("application/json")) {
          return fail("VALIDATION_FAILED", "Content-Type must be application/json");
        }
        const text = await request.text();
        if (new TextEncoder().encode(text).byteLength > maxBodyBytes) {
          return fail("VALIDATION_FAILED", "Request body too large");
        }
        try { body = text ? JSON.parse(text) : {}; } catch {
          return fail("VALIDATION_FAILED", "Invalid JSON body");
        }
      }

      const idempotencyKey = request.headers.get("idempotency-key");
      let idempotencyHash = null;
      let requestFingerprint = null;
      if (idempotencyKey !== null) {
        if (!isIdempotencyKey(idempotencyKey)) return fail("VALIDATION_FAILED", "Invalid idempotency key");
        if (method === "GET" || method === "HEAD") return fail("VALIDATION_FAILED", "Idempotency keys apply only to mutations");
        idempotencyHash = await fingerprint(idempotencyKey);
        requestFingerprint = await fingerprint({ method, path: url.pathname, body: body ?? null });
        const existing = await idempotencyStore.get(idempotencyHash);
        if (existing) {
          if (existing.requestFingerprint !== requestFingerprint) {
            return fail("IDEMPOTENCY_CONFLICT", "Idempotency key already used for a different request");
          }
          if (existing.response) {
            outcome = "allowed";
            return respond(existing.response.status, existing.response.body);
          }
        }
        await idempotencyStore.put(idempotencyHash, { requestFingerprint, status: "in_progress" });
      }

      let result;
      try {
        result = await route.handler({
          request, url, identity, body, requestId,
          headers: request.headers
        });
      } catch (error) {
        if (error?.expose === true && ["VALIDATION_FAILED", "CONFLICT", "NOT_FOUND"].includes(error.code)) {
          return fail(error.code, error.message || "Request failed");
        }
        return fail("INTERNAL_ERROR", "Internal error");
      }

      if (!result || typeof result !== "object" || !Object.hasOwn(result, "status") || !Object.hasOwn(result, "body")) {
        return fail("INTERNAL_ERROR", "Internal error");
      }
      if (!result.body || result.body.apiVersion !== "v1") {
        const envelope = result.status >= 200 && result.status < 300
          ? successEnvelope({ data: result.body, requestId })
          : errorEnvelope({
              code: result.error?.code && ["VALIDATION_FAILED", "CONFLICT", "NOT_FOUND", "FORBIDDEN"].includes(result.error.code)
                ? result.error.code : "INTERNAL_ERROR",
              message: result.error?.message || "Request failed",
              requestId
            });
        result = { ...result, body: envelope };
      }
      if (idempotencyHash && result.status >= 200 && result.status < 500) {
        await idempotencyStore.put(idempotencyHash, {
          requestFingerprint, status: "completed", response: { status: result.status, body: result.body }
        });
      }
      outcome = result.status >= 200 && result.status < 400 ? "allowed" : "denied";
      return respond(result.status, result.body, result.headers);
    } catch {
      return fail("INTERNAL_ERROR", "Internal error");
    } finally {
      await emitAudit({
        requestId,
        actorRef: identity?.subject ? String(identity.subject).slice(0, 128) : "anonymous",
        method,
        path: url.pathname.slice(0, 256),
        status: outcomeStatus,
        outcome,
        timestamp: new Date(now()).toISOString()
      });
    }

    function allowedMethods(path) {
      return [...normalizedRoutes.values()]
        .filter((entry) => entry.path === path && (!entry.flag || featureFlags[entry.flag] === true))
        .map((entry) => entry.method)
        .sort()
        .join(", ");
    }
  };
}

function errorStatus(code) {
  const statuses = {
    VALIDATION_FAILED: 400,
    UNAUTHENTICATED: 401,
    FORBIDDEN: 403,
    NOT_FOUND: 404,
    METHOD_NOT_ALLOWED: 405,
    CONFLICT: 409,
    IDEMPOTENCY_CONFLICT: 409,
    RATE_LIMITED: 429,
    DEPENDENCY_UNAVAILABLE: 503,
    INTERNAL_ERROR: 500
  };
  return statuses[code] || 500;
}
