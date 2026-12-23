// Deterministic technical shell build. No bundler or network dependency is required
// for Phase 1 shells because no business UI is enabled.
import { createHash } from "node:crypto";
import { mkdir, readFile, rm, writeFile } from "node:fs/promises";
import { dirname, join } from "node:path";
import { fileURLToPath } from "node:url";
import { applications } from "../packages/application-registry/index.mjs";
import { renderShellDocument } from "../packages/app-shell/index.mjs";

const ROOT = dirname(dirname(fileURLToPath(import.meta.url)));
const OUT = join(ROOT, "dist", "apps");

export async function buildApps({ only } = {}) {
  const selected = only ? applications.filter((app) => app.id === only) : applications;
  if (only && selected.length !== 1) throw new Error("Unknown application: " + only);
  await rm(OUT, { recursive: true, force: true });
  const outputs = [];
  for (const app of selected) {
    const configModule = await import(join(ROOT, "apps", app.id, "app.config.mjs"));
    const config = configModule.default;
    for (const key of ["id", "name", "hostname", "access"]) {
      if (config[key] !== app[key]) throw new Error(`Manifest mismatch for ${app.id}: ${key}`);
    }
    if (config.enabled !== false) throw new Error(`Application must remain disabled: ${app.id}`);
    const state = app.access === "public" ? "ready" : "unauthenticated";
    const html = renderShellDocument(config, { state, requestPath: "/" });
    const folder = join(OUT, app.id);
    await mkdir(folder, { recursive: true });
    const file = join(folder, "index.html");
    await writeFile(file, html + "\n", { mode: 0o644 });
    const checksum = createHash("sha256").update(html + "\n").digest("hex");
    await writeFile(join(folder, "manifest.json"), JSON.stringify({
      id: app.id,
      hostname: app.hostname,
      state,
      checksum,
      businessFeaturesEnabled: false
    }, null, 2) + "\n");
    outputs.push({ id: app.id, file, checksum });
  }
  return outputs;
}

if (process.argv[1] && import.meta.url === new URL("file:" + process.argv[1]).href) {
  const args = process.argv.slice(2);
  let only;
  if (args.length) {
    if (args.length !== 2 || args[0] !== "--app") throw new Error("Usage: build-apps.mjs [--app <id>]");
    only = args[1];
  }
  const outputs = await buildApps({ only });
  for (const output of outputs) console.log(`${output.id}\t${output.checksum}\t${output.file}`);
}
