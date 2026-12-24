#!/usr/bin/env node
// Read-only post-deploy verification for the development Worker. Derives the
// expected application and service hostnames from the application registry so
// the checks cannot drift from the deployed configuration. Sends GET/HEAD/POST
// requests only; it never authenticates, writes or contacts other services.
import { applications, services } from "../packages/application-registry/index.mjs";

const API = `https://${services.api}/api/v1`;
const failures = [];

function check(condition, message) {
  if (!condition) failures.push(message);
}

async function request(url, init = {}) {
  const response = await fetch(url, { redirect: "manual", ...init, signal: AbortSignal.timeout(20000) });
  const text = await response.text();
  return { status: response.status, headers: response.headers, text };
}

function json(text, label) {
  try {
    return JSON.parse(text);
  } catch {
    failures.push(`${label} did not return JSON`);
    return {};
  }
}

const DISABLED_FLAGS = ["businessFeatures", "documentStorage", "integrationWebhooks"];

async function verifyApi() {
  const health = await request(`${API}/health`);
  check(health.status === 200, `health returned HTTP ${health.status}`);
  const body = json(health.text, "health").data || {};
  check(body.status === "ok" && body.service === "proinspect-core-api", "health identity mismatch");
  check(body.businessFeaturesEnabled === false, "business features reported enabled");
  check(body.authentication === "not-configured", "authentication state unexpected");

  const features = await request(`${API}/features`);
  check(features.status === 200, `features returned HTTP ${features.status}`);
  const flags = json(features.text, "features").data || {};
  for (const key of DISABLED_FLAGS) check(flags[key] === false, `feature ${key} is not false`);

  const session = await request(`${API}/session`);
  check(session.status === 401, `unauthenticated session returned HTTP ${session.status}, expected 401`);
  check(json(session.text, "session").error?.code === "UNAUTHENTICATED", "session error code unexpected");

  const unknown = await request(`${API}/does-not-exist`);
  check(unknown.status === 404, `unknown API route returned HTTP ${unknown.status}, expected 404`);

  const post = await request(`${API}/health`, { method: "POST" });
  check(post.status === 405, `POST to API returned HTTP ${post.status}, expected 405`);
}

function securityHeaders(response, label) {
  const headers = response.headers;
  check(/max-age=\d+/.test(headers.get("strict-transport-security") || ""), `${label} missing HSTS`);
  check(headers.get("x-frame-options") === "DENY", `${label} missing X-Frame-Options DENY`);
  check(headers.get("x-content-type-options") === "nosniff", `${label} missing nosniff`);
  check((headers.get("content-security-policy") || "").includes("default-src 'none'"), `${label} missing CSP`);
}

async function verifyApplications() {
  for (const app of applications) {
    const label = app.hostname;
    const response = await request(`https://${app.hostname}/`);
    check(response.status === 200, `${label} returned HTTP ${response.status}`);
    check(response.text.includes(`<title>${app.name} · ProInspect</title>`), `${label} shell title does not match registry name`);
    check(response.text.includes(`data-app-id="${app.id}"`), `${label} shell identity does not match registry id`);
    check(response.text.includes("Business features: disabled"), `${label} does not show business features disabled`);
    securityHeaders(response, label);

    const post = await request(`https://${app.hostname}/`, { method: "POST" });
    check(post.status === 405, `${label} POST returned HTTP ${post.status}, expected 405`);
  }
}

async function verifyServices() {
  for (const [id, hostname] of Object.entries(services)) {
    if (id === "api") continue;
    // Services other than the API are not application shells and must not serve one.
    const response = await request(`https://${hostname}/`);
    check(!response.text.includes("data-app-id="), `${hostname} serves an application shell`);
    check(response.status === 404, `${hostname} returned HTTP ${response.status}, expected 404`);
  }
}

await verifyApi();
await verifyApplications();
await verifyServices();

if (failures.length > 0) {
  for (const failure of failures) console.error(`FAIL: ${failure}`);
  process.exit(1);
}
console.log(`Deployment verification passed: ${applications.length} application shells, API, and ${Object.keys(services).length - 1} service hostnames.`);
