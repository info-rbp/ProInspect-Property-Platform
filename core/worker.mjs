// Central Cloudflare Worker entrypoint. API traffic goes to core/api.mjs; registered
// application hostnames receive their technical shell. All other requests are 404.
import { applicationForHostname, handleApi, shellResponse, API_BASE } from "./api.mjs";

const NOT_FOUND_HEADERS = Object.freeze({
  "content-type": "application/json; charset=utf-8",
  "cache-control": "no-store",
  "x-content-type-options": "nosniff"
});

export default {
  async fetch(request) {
    const url = new URL(request.url);
    if (url.pathname === API_BASE || url.pathname.startsWith(API_BASE + "/")) {
      return handleApi(request);
    }
    if (request.method !== "GET") {
      return new Response(JSON.stringify({ error: "Method not allowed" }), {
        status: 405,
        headers: { ...NOT_FOUND_HEADERS, allow: "GET" }
      });
    }
    const app = applicationForHostname(url.hostname);
    if (app) return shellResponse(app, url.pathname);
    return new Response(JSON.stringify({ error: "Not found" }), { status: 404, headers: NOT_FOUND_HEADERS });
  }
};
