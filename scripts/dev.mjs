import { createServer } from "node:http";
import { applications } from "../packages/application-registry/index.mjs";
import { foundationHealth, listApplicationShells } from "../core/index.mjs";
import { renderShellDocument } from "../packages/app-shell/index.mjs";

function send(res, status, type, body, extraHeaders = {}) {
  res.writeHead(status, {
    "content-type": type,
    "cache-control": "no-store",
    "x-content-type-options": "nosniff",
    "referrer-policy": "no-referrer",
    "content-security-policy": "default-src 'none'; style-src 'unsafe-inline'; base-uri 'none'; form-action 'none'; frame-ancestors 'none'",
    ...extraHeaders
  });
  res.end(body);
}

export function createPreviewServer() {
  return createServer((req, res) => {
    if (req.method !== "GET") {
      return send(res, 405, "text/plain; charset=utf-8", "Method not allowed", { allow: "GET" });
    }
    const path = (req.url || "/").split("?")[0];
    const json = (value) => send(res, 200, "application/json; charset=utf-8", JSON.stringify(value));
    if (path === "/api/v1/health") return json(foundationHealth());
    if (path === "/api/v1/applications") return json(listApplicationShells());
    if (path === "/") {
      const links = applications.map((app) => `<li><a href="/apps/${app.id}">${app.name}</a> <span>(${app.hostname})</span></li>`).join("");
      const body = `<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1"><title>ProInspect foundation</title></head><body><main><h1>ProInspect foundation</h1><p>Local technical scaffold only. No authentication or business functionality is enabled.</p><ul>${links}</ul></main></body></html>`;
      return send(res, 200, "text/html; charset=utf-8", body);
    }
    const app = applications.find((entry) => path === "/apps/" + entry.id);
    if (app) {
      const state = app.access === "public" ? "ready" : "unauthenticated";
      return send(res, 200, "text/html; charset=utf-8", renderShellDocument(app, { state, requestPath: "/apps/" + app.id }));
    }
    return send(res, 404, "text/plain; charset=utf-8", "Not found");
  });
}

if (process.argv[1] && import.meta.url === new URL("file:" + process.argv[1]).href) {
  const port = Number(process.env.PORT || 8787);
  if (!Number.isInteger(port) || port < 1 || port > 65535) throw new Error("Invalid PORT");
  createPreviewServer().listen(port, "127.0.0.1", () => console.log("Local foundation preview: http://127.0.0.1:" + port));
}
