// Central Cloudflare Worker API for ProInspect Core API v1.
// Routing is explicit: every route declares its access level and feature flag.
// No external integration is contacted here; unavailable integrations are reported honestly.

import { applications, services } from "../packages/application-registry/index.mjs";
import { createApiFoundation } from "../packages/api-foundation/index.mjs";
import { renderShellDocument } from "../packages/app-shell/index.mjs";

export const API_BASE = "/api/v1";

// Integration states required by the Phase 1 availability model. The Worker holds
// no adapter credentials, so every integration reports "not-connected" until a
// separately approved adapter configuration exists.
export const INTEGRATION_STATES = Object.freeze(["configured", "available", "unavailable", "disabled", "not-connected"]);

export const INTEGRATIONS = Object.freeze([
  "frappe", "erpnext", "hrms", "crm", "helpdesk", "insights", "telephony",
  "flow-server", "proinspect-connect", "keycloak", "documenso"
].map((id) => Object.freeze({ id, state: "not-connected" })));

export const FEATURE_FLAGS = Object.freeze({
  businessFeatures: false,
  documentStorage: false,
  integrationWebhooks: false
});

const SECURITY_HEADERS = Object.freeze({
  "x-content-type-options": "nosniff",
  "referrer-policy": "no-referrer",
  "x-frame-options": "DENY",
  "strict-transport-security": "max-age=31536000; includeSubDomains",
  "content-security-policy": "default-src 'none'; style-src 'unsafe-inline'; base-uri 'none'; form-action 'none'; frame-ancestors 'none'"
});

const APP_ORIGINS = new Set(applications.map((app) => `https://${app.hostname}`));

function publicApplication({ id, name, hostname, access, enabled }) {
  return Object.freeze({ id, name, hostname, access, enabled, features: [] });
}

const api = createApiFoundation({
  featureFlags: FEATURE_FLAGS,
  // No identity provider is wired in Phase 1. Protected routes therefore fail closed.
  authenticate: async () => null,
  authorize: async () => false,
  routes: {
    "GET /api/v1/health": {
      access: "public",
      handler: async () => ({
        status: 200,
        body: {
          service: "proinspect-core-api",
          status: "ok",
          phase: "phase-1",
          businessFeaturesEnabled: false,
          authentication: "not-configured"
        }
      })
    },
    "GET /api/v1/applications": {
      access: "public",
      handler: async () => ({ status: 200, body: applications.map(publicApplication) })
    },
    "GET /api/v1/services": {
      access: "public",
      handler: async () => ({ status: 200, body: Object.entries(services).map(([id, hostname]) => ({ id, hostname })) })
    },
    "GET /api/v1/integrations": {
      access: "public",
      handler: async () => ({ status: 200, body: INTEGRATIONS })
    },
    "GET /api/v1/features": {
      access: "public",
      handler: async () => ({ status: 200, body: FEATURE_FLAGS })
    },
    "GET /api/v1/session": {
      access: "authenticated",
      handler: async ({ identity }) => ({ status: 200, body: { subject: identity.subject } })
    }
  }
});

function allowedOrigin(request) {
  const origin = request.headers.get("origin");
  return origin && APP_ORIGINS.has(origin) ? origin : null;
}

function withCors(response, origin) {
  if (!origin) return response;
  const headers = new Headers(response.headers);
  headers.set("access-control-allow-origin", origin);
  headers.set("vary", "Origin");
  return new Response(response.body, { status: response.status, headers });
}

/** Routes an API request. Non-API traffic is handled by the Worker entrypoint. */
export async function handleApi(request) {
  const origin = allowedOrigin(request);
  if (request.method === "OPTIONS") {
    const headers = new Headers({ ...SECURITY_HEADERS, "cache-control": "no-store", vary: "Origin" });
    if (origin) {
      headers.set("access-control-allow-origin", origin);
      headers.set("access-control-allow-methods", "GET");
      headers.set("access-control-max-age", "600");
    }
    return new Response(null, { status: 204, headers });
  }
  const response = await api(request);
  const headers = new Headers(response.headers);
  for (const [name, value] of Object.entries(SECURITY_HEADERS)) headers.set(name, value);
  return withCors(new Response(response.body, { status: response.status, headers }), origin);
}

/** Serves the technical shell for a registered application hostname. */
export function shellResponse(app, path) {
  const state = app.access === "public" ? "ready" : "unauthenticated";
  const html = renderShellDocument(app, { state, requestPath: path });
  return new Response(html, {
    status: 200,
    headers: {
      ...SECURITY_HEADERS,
      "content-type": "text/html; charset=utf-8",
      "cache-control": "no-store"
    }
  });
}

export function applicationForHostname(hostname) {
  return applications.find((app) => app.hostname === hostname) || null;
}
