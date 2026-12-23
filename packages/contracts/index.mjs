// Canonical, transport-neutral contracts for ProInspect Core API v1.
// These contracts carry technical envelopes only. Business schemas require
// an approved requirement identifier before they may be added here.

export const API_VERSION = "v1";

export const ERROR_CATALOG = Object.freeze({
  VALIDATION_FAILED: Object.freeze({ status: 400, retryable: false }),
  UNAUTHENTICATED: Object.freeze({ status: 401, retryable: false }),
  FORBIDDEN: Object.freeze({ status: 403, retryable: false }),
  NOT_FOUND: Object.freeze({ status: 404, retryable: false }),
  METHOD_NOT_ALLOWED: Object.freeze({ status: 405, retryable: false }),
  CONFLICT: Object.freeze({ status: 409, retryable: false }),
  IDEMPOTENCY_CONFLICT: Object.freeze({ status: 409, retryable: false }),
  RATE_LIMITED: Object.freeze({ status: 429, retryable: true }),
  DEPENDENCY_UNAVAILABLE: Object.freeze({ status: 503, retryable: true }),
  INTERNAL_ERROR: Object.freeze({ status: 500, retryable: false })
});

const REQUEST_ID_PATTERN = /^[A-Za-z0-9][A-Za-z0-9._-]{7,127}$/;
const SAFE_HEADER_PATTERN = /^[A-Za-z0-9._-]+$/;

export function isRequestId(value) {
  return typeof value === "string" && REQUEST_ID_PATTERN.test(value);
}

export function createRequestId(cryptoImpl = globalThis.crypto) {
  if (!cryptoImpl || typeof cryptoImpl.getRandomValues !== "function") {
    throw new Error("A cryptographic random source is required for request identifiers");
  }
  const bytes = new Uint8Array(16);
  cryptoImpl.getRandomValues(bytes);
  const hex = Array.from(bytes, (value) => value.toString(16).padStart(2, "0")).join("");
  return "req_" + hex;
}

export function requireRequestId(value) {
  if (!isRequestId(value)) throw new TypeError("Invalid request identifier");
  return value;
}

export function isIdempotencyKey(value) {
  return typeof value === "string" && /^[A-Za-z0-9][A-Za-z0-9._:-]{7,199}$/.test(value);
}

export function normalizeRequestHeaders(input = {}) {
  const headers = {};
  for (const [name, value] of Object.entries(input)) {
    const lower = String(name).toLowerCase();
    if (!SAFE_HEADER_PATTERN.test(lower)) throw new TypeError("Invalid header name");
    if (typeof value !== "string") throw new TypeError("Header values must be strings");
    if (["authorization", "cookie", "set-cookie", "x-proinspect-secret"].includes(lower)) continue;
    headers[lower] = value;
  }
  return Object.freeze(headers);
}

export function successEnvelope({ data, requestId, meta = {} }) {
  requireRequestId(requestId);
  return Object.freeze({
    apiVersion: API_VERSION,
    requestId,
    data,
    meta: Object.freeze({ ...meta })
  });
}

export function errorEnvelope({ code, message, requestId, details, retryable }) {
  if (!Object.hasOwn(ERROR_CATALOG, code)) throw new TypeError("Unknown API error code");
  requireRequestId(requestId);
  if (typeof message !== "string" || !message.trim()) throw new TypeError("Error message required");
  const entry = ERROR_CATALOG[code];
  const error = { code, message: message.trim(), retryable: retryable ?? entry.retryable };
  if (details !== undefined) error.details = details;
  return Object.freeze({ apiVersion: API_VERSION, requestId, error: Object.freeze(error) });
}

export class ApiError extends Error {
  constructor(code, message, { status, requestId, details, retryable, cause } = {}) {
    super(message || "Request failed", cause ? { cause } : undefined);
    this.name = "ApiError";
    this.code = code;
    const entry = ERROR_CATALOG[code];
    this.status = status ?? entry?.status ?? 500;
    this.retryable = retryable ?? entry?.retryable ?? false;
    this.requestId = requestId;
    if (details !== undefined) this.details = details;
  }
}

export function validateEnvelope(value) {
  if (!value || typeof value !== "object" || Array.isArray(value)) {
    throw new TypeError("API response must be a JSON object");
  }
  if (value.apiVersion !== API_VERSION) throw new TypeError("Unsupported API version");
  if (!isRequestId(value.requestId)) throw new TypeError("API response is missing a valid requestId");
  const hasData = Object.hasOwn(value, "data");
  const hasError = Object.hasOwn(value, "error");
  if (hasData === hasError) throw new TypeError("API response must contain exactly one of data or error");
  if (hasError) {
    if (!value.error || typeof value.error !== "object" || !Object.hasOwn(ERROR_CATALOG, value.error.code)) {
      throw new TypeError("API response contains an unknown error code");
    }
    if (typeof value.error.message !== "string" || !value.error.message.trim()) {
      throw new TypeError("API error is missing a message");
    }
  }
  return value;
}

export function errorResponse(code, message, { requestId, details, retryable, headers = {} } = {}) {
  if (!isRequestId(requestId)) throw new TypeError("Valid requestId required for error response");
  const envelope = errorEnvelope({ code, message, requestId, details, retryable });
  const entry = ERROR_CATALOG[code];
  return Object.freeze({
    status: entry.status,
    headers: Object.freeze({
      "content-type": "application/json; charset=utf-8",
      "cache-control": "no-store",
      "x-content-type-options": "nosniff",
      "x-request-id": requestId,
      ...headers
    }),
    body: envelope
  });
}
