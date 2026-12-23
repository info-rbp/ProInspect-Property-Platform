import { createHash, randomUUID } from "node:crypto";

export class IntegrationDisabledError extends Error {
  constructor(provider) {
    super(`${provider} integration is disabled until configured and approved`);
    this.name = "IntegrationDisabledError";
    this.code = "INTEGRATION_DISABLED";
    this.provider = provider;
  }
}

export class IntegrationError extends Error {
  constructor(message, { provider, status, retryable = false, cause } = {}) {
    super(message, cause ? { cause } : undefined);
    this.name = "IntegrationError";
    this.code = status === 429 ? "RATE_LIMITED" : retryable ? "DEPENDENCY_UNAVAILABLE" : "INTEGRATION_FAILED";
    this.provider = provider;
    this.status = status;
    this.retryable = retryable;
  }
}

export function validateBaseUrl(value, { allowHttpLoopback = false } = {}) {
  let url;
  try {
    url = new URL(value);
  } catch {
    throw new TypeError("Integration base URL must be absolute");
  }
  if (url.username || url.password) throw new TypeError("Credentials must not be embedded in URLs");
  const loopback = ["127.0.0.1", "localhost", "::1"].includes(url.hostname) || url.hostname.endsWith(".localhost");
  if (url.protocol !== "https:" && !(allowHttpLoopback && url.protocol === "http:" && loopback)) {
    throw new TypeError("Integration base URL must use HTTPS");
  }
  if (url.search || url.hash) throw new TypeError("Integration base URL must not contain query or fragment");
  return url.toString().replace(/\/$/, "");
}

const RETRYABLE_STATUS = new Set([429, 502, 503, 504]);
const SENSITIVE = /authorization|token|secret|password|cookie/i;

export function redactObject(value, depth = 0) {
  if (depth > 4) return "[truncated]";
  if (Array.isArray(value)) return value.map((entry) => redactObject(entry, depth + 1));
  if (value && typeof value === "object") {
    return Object.fromEntries(Object.entries(value).map(([key, entry]) => [
      key,
      SENSITIVE.test(key) ? "[redacted]" : redactObject(entry, depth + 1)
    ]));
  }
  return value;
}

/**
 * Narrow provider adapter base. It performs no implicit retries for mutating
 * operations unless the caller supplies an idempotency key.
 */
export function createJsonAdapter({
  provider,
  baseUrl,
  enabled = false,
  fetchImpl = globalThis.fetch,
  getHeaders = async () => ({}),
  timeoutMs = 8_000,
  maxAttempts = 2,
  retryDelayMs = 100,
  allowHttpLoopback = false
}) {
  if (!provider) throw new TypeError("Adapter provider name required");
  if (typeof fetchImpl !== "function") throw new TypeError("fetch implementation required");
  if (!Number.isInteger(timeoutMs) || timeoutMs < 1) throw new TypeError("Invalid timeout");
  if (!Number.isInteger(maxAttempts) || maxAttempts < 1 || maxAttempts > 3) throw new TypeError("Invalid attempt count");
  const normalizedBase = validateBaseUrl(baseUrl, { allowHttpLoopback });

  async function request(path, { method = "GET", body, headers = {}, idempotencyKey, signal } = {}) {
    if (enabled !== true) throw new IntegrationDisabledError(provider);
    if (typeof path !== "string" || !path.startsWith("/") || path.startsWith("//") || /[\r\n]/.test(path)) {
      throw new TypeError("Invalid integration path");
    }
    const verb = method.toUpperCase();
    if (!["GET", "HEAD", "POST", "PUT", "PATCH", "DELETE"].includes(verb)) throw new TypeError("Unsupported method");
    if (verb !== "GET" && verb !== "HEAD" && !idempotencyKey) {
      throw new TypeError("Mutating integration calls require an explicit idempotency key");
    }
    const attempts = verb === "GET" || verb === "HEAD" || idempotencyKey ? maxAttempts : 1;
    let lastError;
    for (let attempt = 1; attempt <= attempts; attempt += 1) {
      const controller = new AbortController();
      const timer = setTimeout(() => controller.abort(), timeoutMs);
      const abortExternal = () => controller.abort();
      signal?.addEventListener("abort", abortExternal, { once: true });
      try {
        const authHeaders = await getHeaders();
        const requestHeaders = {
          accept: "application/json",
          ...Object.fromEntries(Object.entries(authHeaders).map(([name, value]) => [String(name).toLowerCase(), value])),
          ...Object.fromEntries(Object.entries(headers).map(([name, value]) => [String(name).toLowerCase(), value]))
        };
        if (body !== undefined) requestHeaders["content-type"] = "application/json";
        if (idempotencyKey) requestHeaders["idempotency-key"] = idempotencyKey;
        const response = await fetchImpl(normalizedBase + path, {
          method: verb,
          headers: requestHeaders,
          body: body === undefined ? undefined : JSON.stringify(body),
          signal: controller.signal,
          credentials: "omit",
          redirect: "error"
        });
        const text = await response.text();
        let data;
        if (text) {
          try { data = JSON.parse(text); } catch {
            throw new IntegrationError("Integration returned non-JSON content", { provider, status: response.status });
          }
        }
        if (!response.ok) {
          const retryable = RETRYABLE_STATUS.has(response.status);
          const error = new IntegrationError(`Integration request failed (${response.status})`, {
            provider, status: response.status, retryable
          });
          if (retryable && attempt < attempts) {
            lastError = error;
            if (retryDelayMs) await new Promise((resolve) => setTimeout(resolve, retryDelayMs * attempt));
            continue;
          }
          throw error;
        }
        return { status: response.status, data };
      } catch (error) {
        if (error instanceof IntegrationError) {
          if (error.retryable && attempt < attempts) {
            lastError = error;
            continue;
          }
          throw error;
        }
        if (signal?.aborted) throw error;
        lastError = new IntegrationError("Integration dependency unavailable", {
          provider, retryable: true, cause: error
        });
        if (attempt < attempts) {
          if (retryDelayMs) await new Promise((resolve) => setTimeout(resolve, retryDelayMs * attempt));
          continue;
        }
        throw lastError;
      } finally {
        clearTimeout(timer);
        signal?.removeEventListener("abort", abortExternal);
      }
    }
    throw lastError || new IntegrationError("Integration request failed", { provider });
  }

  return Object.freeze({ provider, request });
}

export function createCorrelationId() {
  return randomUUID();
}

export function scrubError(error) {
  return {
    name: error?.name || "Error",
    code: error?.code || "UNKNOWN",
    message: typeof error?.message === "string" ? error.message.slice(0, 300) : "Error",
    status: Number.isInteger(error?.status) ? error.status : undefined
  };
}

export function fingerprint(value) {
  if (typeof value !== "string") throw new TypeError("Value to fingerprint must be a string");
  return createHash("sha256").update(value).digest("hex");
}
