import { createRequestId, isIdempotencyKey } from "../contracts/index.mjs";

const BODY_METHODS = new Set(["POST", "PUT", "PATCH", "DELETE"]);
const DEFAULT_TIMEOUT_MS = 10_000;
const REDACTED_HEADERS = new Set(["authorization", "cookie", "x-proinspect-secret"]);

function safePath(path) {
  if (typeof path !== "string" || !path.startsWith("/") || path.startsWith("//")) {
    throw new TypeError("API path must be a single absolute path");
  }
  if (/[\r\n]/.test(path)) throw new TypeError("Invalid API path");
  return path;
}

function abortError(cause) {
  const error = new Error("Request aborted");
  error.name = "AbortError";
  error.cause = cause;
  return error;
}

/**
 * Shared browser/server API client. It carries bearer tokens in memory only,
 * attaches canonical request metadata and never logs credentials or request bodies.
 */
export function createApiClient({
  baseUrl = "",
  fetchImpl = globalThis.fetch,
  getAccessToken,
  timeoutMs = DEFAULT_TIMEOUT_MS,
  generateRequestId = createRequestId,
  defaultHeaders = {}
} = {}) {
  if (typeof fetchImpl !== "function") throw new TypeError("fetch implementation required");
  if (!Number.isInteger(timeoutMs) || timeoutMs < 1) throw new TypeError("Invalid timeout");

  async function request(path, {
    method = "GET",
    body,
    headers = {},
    requestId = generateRequestId(),
    idempotencyKey,
    auth = true,
    signal,
    timeout = timeoutMs
  } = {}) {
    const verb = String(method).toUpperCase();
    safePath(path);
    const requestHeaders = {
      accept: "application/json",
      "x-request-id": requestId,
      ...Object.fromEntries(
        Object.entries(defaultHeaders).map(([name, value]) => [name.toLowerCase(), value])
      )
    };
    for (const [name, value] of Object.entries(headers)) {
      requestHeaders[name.toLowerCase()] = value;
    }

    if (auth) {
      const token = typeof getAccessToken === "function" ? await getAccessToken() : null;
      if (typeof token === "string" && token.length > 0) {
        requestHeaders.authorization = "Bearer " + token;
      }
    } else {
      delete requestHeaders.authorization;
    }

    if (BODY_METHODS.has(verb) && body !== undefined) {
      requestHeaders["content-type"] = "application/json";
      if (idempotencyKey !== undefined) {
        if (!isIdempotencyKey(idempotencyKey)) throw new TypeError("Invalid idempotency key");
        requestHeaders["idempotency-key"] = idempotencyKey;
      }
    }

    for (const name of REDACTED_HEADERS) {
      if (typeof requestHeaders[name] !== "string" && requestHeaders[name] !== undefined) {
        throw new TypeError("Credential headers must be strings");
      }
    }

    const controller = new AbortController();
    const timer = setTimeout(() => controller.abort(new Error("timeout")), timeout);
    const onAbort = () => controller.abort(signal.reason);
    if (signal) {
      if (signal.aborted) onAbort();
      else signal.addEventListener("abort", onAbort, { once: true });
    }

    let response;
    try {
      response = await fetchImpl(baseUrl + path, {
        method: verb,
        headers: requestHeaders,
        body: body === undefined ? undefined : JSON.stringify(body),
        signal: controller.signal,
        credentials: "omit",
        redirect: "error"
      });
    } catch (cause) {
      if (signal?.aborted) throw abortError(signal.reason);
      const timeoutError = new Error("API dependency unavailable", { cause });
      timeoutError.code = "DEPENDENCY_UNAVAILABLE";
      timeoutError.retryable = true;
      throw timeoutError;
    } finally {
      clearTimeout(timer);
      signal?.removeEventListener("abort", onAbort);
    }

    const responseRequestId = response.headers.get("x-request-id") || requestId;
    let payload;
    try {
      payload = await response.json();
    } catch (cause) {
      const error = new Error("API returned a non-JSON response", { cause });
      error.status = response.status;
      error.requestId = responseRequestId;
      throw error;
    }

    if (!payload || typeof payload !== "object" || !("apiVersion" in payload)) {
      const error = new Error("API returned a malformed response envelope");
      error.status = response.status;
      error.requestId = responseRequestId;
      throw error;
    }

    if (!response.ok || Object.hasOwn(payload, "error")) {
      const failure = payload.error || {};
      const error = new Error(typeof failure.message === "string" ? failure.message : "Request failed");
      error.name = "ApiError";
      error.code = failure.code || "INTERNAL_ERROR";
      error.status = response.status;
      error.requestId = payload.requestId || responseRequestId;
      error.retryable = Boolean(failure.retryable);
      if (failure.details !== undefined) error.details = failure.details;
      throw error;
    }

    return payload;
  }

  return Object.freeze({
    request,
    get: (path, options = {}) => request(path, { ...options, method: "GET" }),
    post: (path, body, options = {}) => request(path, { ...options, method: "POST", body })
  });
}
