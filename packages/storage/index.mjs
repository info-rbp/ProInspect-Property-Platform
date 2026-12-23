// Provider-independent private object storage interface for Cloudflare R2.
// Object keys are never public URLs and browsers never receive bucket credentials.

const KEY_SEGMENT = /^[a-z0-9][a-z0-9._-]{0,127}$/;
const MAX_KEY_LENGTH = 512;
const ALLOWED_CLASSIFICATIONS = new Set(["private", "confidential"]);

function validateKey(key) {
  if (typeof key !== "string" || key.length < 3 || key.length > MAX_KEY_LENGTH) {
    throw new TypeError("Invalid object key");
  }
  if (key.startsWith("/") || key.endsWith("/") || key.includes("//") || key.includes("..") || key.includes("\\")) {
    throw new TypeError("Invalid object key traversal");
  }
  const segments = key.split("/");
  if (!segments.every((segment) => KEY_SEGMENT.test(segment))) {
    throw new TypeError("Invalid object key segment");
  }
  return key;
}

function encodeBody(body) {
  if (typeof body === "string") {
    const bytes = new TextEncoder().encode(body);
    return { stream: bytes, size: bytes.byteLength };
  }
  if (body instanceof Uint8Array) return { stream: body, size: body.byteLength };
  if (body instanceof ArrayBuffer) {
    const bytes = new Uint8Array(body);
    return { stream: bytes, size: bytes.byteLength };
  }
  throw new TypeError("Object body must be a string, Uint8Array or ArrayBuffer");
}

export async function sha256Hex(bytes) {
  const digest = await globalThis.crypto.subtle.digest("SHA-256", bytes);
  return Array.from(new Uint8Array(digest), (value) => value.toString(16).padStart(2, "0")).join("");
}

/**
 * Wrap a private R2 bucket binding. No public URLs, signed URLs or ACL bypasses
 * are exposed. A caller-supplied maximum object size is mandatory.
 */
export function createPrivateObjectStore({ bucket, maxBytes, allowedContentTypes = [] }) {
  if (!bucket || typeof bucket.put !== "function" || typeof bucket.get !== "function" ||
      typeof bucket.head !== "function" || typeof bucket.delete !== "function") {
    throw new TypeError("R2-compatible bucket binding required");
  }
  if (!Number.isSafeInteger(maxBytes) || maxBytes < 1) throw new TypeError("Positive maxBytes required");
  if (!Array.isArray(allowedContentTypes)) throw new TypeError("allowedContentTypes must be an array");

  async function put(key, body, {
    contentType = "application/octet-stream",
    classification = "private",
    metadata = {},
    expectedSha256,
    overwrite = false
  } = {}) {
    validateKey(key);
    if (!ALLOWED_CLASSIFICATIONS.has(classification)) throw new TypeError("Invalid data classification");
    if (typeof contentType !== "string" || !/^[a-z0-9.+-]+\/[a-z0-9.+-]+$/i.test(contentType)) {
      throw new TypeError("Invalid content type");
    }
    if (allowedContentTypes.length && !allowedContentTypes.includes(contentType)) {
      throw new TypeError("Content type not permitted for this store");
    }
    const encoded = encodeBody(body);
    if (encoded.size > maxBytes) throw new RangeError("Object exceeds maximum permitted size");
    const checksum = await sha256Hex(encoded.stream);
    if (expectedSha256 !== undefined && expectedSha256 !== checksum) throw new Error("Object checksum mismatch");
    if (!overwrite) {
      const existing = await bucket.head(key);
      if (existing) throw new Error("Object already exists");
    }
    const customMetadata = { sha256: checksum, classification };
    for (const [name, value] of Object.entries(metadata)) {
      if (!/^[a-z0-9_-]{1,40}$/.test(name)) throw new TypeError("Invalid metadata name");
      if (typeof value !== "string" || value.length > 256 || /[\r\n]/.test(value)) {
        throw new TypeError("Invalid metadata value");
      }
      customMetadata[name] = value;
    }
    await bucket.put(key, encoded.stream, {
      httpMetadata: { contentType },
      customMetadata
    });
    return Object.freeze({ key, size: encoded.size, sha256: checksum, contentType, classification });
  }

  async function get(key) {
    validateKey(key);
    const object = await bucket.get(key);
    if (!object) return null;
    return object;
  }

  async function head(key) {
    validateKey(key);
    const object = await bucket.head(key);
    if (!object) return null;
    const metadata = object.customMetadata || {};
    return Object.freeze({
      key,
      size: object.size,
      contentType: object.httpMetadata?.contentType || "application/octet-stream",
      classification: metadata.classification || "private",
      sha256: metadata.sha256 || null
    });
  }

  async function remove(key, { confirm } = {}) {
    validateKey(key);
    if (confirm !== true) throw new Error("Object deletion requires explicit confirmation");
    await bucket.delete(key);
  }

  async function list({ prefix = "", limit = 100, cursor } = {}) {
    if (prefix) {
      validateKey(prefix.endsWith("/") ? prefix.slice(0, -1) : prefix);
    }
    if (!Number.isInteger(limit) || limit < 1 || limit > 1000) throw new TypeError("Invalid list limit");
    const result = await bucket.list({ prefix, limit, cursor });
    return Object.freeze({
      objects: Object.freeze((result.objects || []).map((entry) => Object.freeze({
        key: validateKey(entry.key),
        size: entry.size,
        uploaded: entry.uploaded instanceof Date ? entry.uploaded.toISOString() : entry.uploaded
      }))),
      truncated: Boolean(result.truncated),
      cursor: result.truncated ? result.cursor : null
    });
  }

  return Object.freeze({ put, get, head, remove, list, maxBytes, private: true });
}

/** Deterministic in-memory bucket binding for unit tests only. */
export function createMemoryBucket() {
  const objects = new Map();
  return {
    async put(key, value, options = {}) {
      const bytes = value instanceof Uint8Array ? value.slice() : new Uint8Array(value);
      objects.set(key, {
        bytes,
        httpMetadata: options.httpMetadata || {},
        customMetadata: options.customMetadata || {}
      });
    },
    async get(key) {
      const entry = objects.get(key);
      if (!entry) return null;
      return {
        size: entry.bytes.byteLength,
        httpMetadata: entry.httpMetadata,
        customMetadata: entry.customMetadata,
        async arrayBuffer() { return entry.bytes.slice().buffer; },
        async text() { return new TextDecoder().decode(entry.bytes); }
      };
    },
    async head(key) {
      const entry = objects.get(key);
      if (!entry) return null;
      return {
        key,
        size: entry.bytes.byteLength,
        httpMetadata: entry.httpMetadata,
        customMetadata: entry.customMetadata
      };
    },
    async delete(key) { objects.delete(key); },
    async list({ prefix = "", limit = 100, cursor } = {}) {
      const keys = [...objects.keys()].filter((key) => key.startsWith(prefix)).sort();
      const start = cursor ? Number(cursor) : 0;
      const page = keys.slice(start, start + limit);
      const truncated = start + limit < keys.length;
      return {
        objects: page.map((key) => ({
          key,
          size: objects.get(key).bytes.byteLength,
          uploaded: new Date(0)
        })),
        truncated,
        cursor: truncated ? String(start + limit) : undefined
      };
    }
  };
}
