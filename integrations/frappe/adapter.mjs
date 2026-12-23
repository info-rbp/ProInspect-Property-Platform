import { createJsonAdapter } from "../index.mjs";

export function createFrappeAdapter({
  baseUrl,
  site,
  apiKey,
  apiSecret,
  enabled = false,
  fetchImpl = globalThis.fetch,
  timeoutMs = 8_000
} = {}) {
  if (!site || !/^[a-z0-9.-]+$/i.test(site)) throw new TypeError("Frappe site hostname required");
  const adapter = createJsonAdapter({
    provider: "frappe",
    baseUrl,
    enabled,
    fetchImpl,
    timeoutMs,
    allowHttpLoopback: true,
    getHeaders: async () => {
      const headers = { host: site };
      if (apiKey || apiSecret) {
        if (!apiKey || !apiSecret) throw new Error("Both Frappe API key and secret are required");
        headers.authorization = "token " + apiKey + ":" + apiSecret;
      }
      return headers;
    }
  });

  return Object.freeze({
    provider: "frappe",
    site,
    async ping() {
      const response = await adapter.request("/api/method/ping");
      if (response.data?.message !== "pong") throw new Error("Unexpected Frappe ping response");
      return true;
    },
    async callMethod(method, { params, method: verb = "GET", idempotencyKey, signal } = {}) {
      if (!/^[a-z0-9_.]+$/i.test(method)) throw new TypeError("Invalid Frappe method name");
      let path = "/api/method/" + method;
      if (verb === "GET" && params) path += "?" + new URLSearchParams(params).toString();
      return adapter.request(path, { method: verb, body: verb === "GET" ? undefined : params, idempotencyKey, signal });
    }
  });
}
