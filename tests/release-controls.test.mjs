import test from "node:test";
import assert from "node:assert/strict";
import { readFile } from "node:fs/promises";
import { spawnSync } from "node:child_process";

const read = (path) => readFile(new URL("../" + path, import.meta.url), "utf8");

test("release workflow separates candidate, accepted and approved channels", async () => {
  const workflow = await read(".github/workflows/build-frappe.yml");
  for (const channel of ["candidate", "accept", "approve"]) {
    assert.match(workflow, new RegExp(`- ${channel}`));
  }
  assert.match(workflow, /^\s+digest:\n/m);
  assert.match(workflow, /environment: frappe-accepted/);
  assert.match(workflow, /environment: frappe-approved/);
  assert.match(workflow, /inputs\.channel == 'candidate'/);
  assert.match(workflow, /inputs\.channel == 'accept'/);
  assert.match(workflow, /inputs\.channel == 'approve'/);
});

test("candidate job publishes only immutable commit tags and never 16-dev", async () => {
  const workflow = await read(".github/workflows/build-frappe.yml");
  const candidate = workflow.slice(workflow.indexOf("  candidate-build:"), workflow.indexOf("  accept-digest:"));
  assert.ok(candidate.length > 1000);
  assert.doesNotMatch(candidate, /\$IMAGE_NAME:16-dev/);
  assert.doesNotMatch(candidate, /--tag[ =]["']?[^\n]*16-dev/);
  assert.doesNotMatch(candidate, /imagetools create/);
  assert.match(candidate, /IMAGE_NAME:sha-\$GITHUB_SHA/);
  assert.match(candidate, /Refusing to overwrite existing immutable commit tag/);
  assert.match(candidate, /docker buildx build/);
  assert.match(candidate, /python3 infrastructure\/frappe\/lock\.py audit/);
  assert.match(candidate, /python3 infrastructure\/frappe\/test_phase1\.py/);
  assert.match(candidate, /services\/frappe\/proinspect_connect\/tests/);
  assert.match(candidate, /python3 -u infrastructure\/runtime\/scripts\/frappe_ci\.py --apply/);
  const acceptance = candidate.indexOf("Exercise disposable site acceptance and restore");
  const publication = candidate.indexOf("Publish immutable commit image only");
  assert.ok(acceptance !== -1 && acceptance < publication, "site acceptance must run before immutable publication");
  assert.match(candidate, /localApps/);
  assert.match(candidate, /local-apps/);
  assert.match(candidate, /env\/bin\/python \/opt\/phase1\.py verify-image/);
  assert.doesNotMatch(candidate, /for app in frappe erpnext/);
  assert.match(candidate, /permissions:\n\s+contents: read\n\s+packages: write/);
});

test("acceptance and promotion verify existing digests behind protected environments", async () => {
  const workflow = await read(".github/workflows/build-frappe.yml");
  const accept = workflow.slice(workflow.indexOf("  accept-digest:"), workflow.indexOf("  approve-digest:"));
  const approve = workflow.slice(workflow.indexOf("  approve-digest:"));
  assert.match(accept, /environment: frappe-accepted/);
  assert.match(accept, /\^sha256:\[a-f0-9\]\{64\}\$/);
  assert.match(accept, /docker buildx imagetools inspect "\$IMAGE_NAME@\$ACCEPT_DIGEST"/);
  assert.doesNotMatch(accept, /docker push/);
  assert.doesNotMatch(accept, /imagetools create/);
  assert.doesNotMatch(accept, /buildx build/);
  assert.match(accept, /packages: read/);

  assert.match(approve, /environment: frappe-approved/);
  assert.match(approve, /\^sha256:\[a-f0-9\]\{64\}\$/);
  assert.match(approve, /docker buildx imagetools inspect "\$IMAGE_NAME@\$APPROVE_DIGEST"/);
  assert.match(approve, /docker buildx imagetools create \\\n\s+--tag "\$IMAGE_NAME:16-dev" \\\n\s+"\$IMAGE_NAME@\$APPROVE_DIGEST"/);
  assert.doesNotMatch(approve, /buildx build/);
  assert.match(approve, /packages: write/);
});

test("workflow actions are pinned to immutable commit SHAs with version comments", async () => {
  const workflow = await read(".github/workflows/build-frappe.yml");
  const uses = [...workflow.matchAll(/uses:\s+([^\s#]+)(\s+#.*)?/g)];
  assert.ok(uses.length >= 4);
  for (const [, action, comment] of uses) {
    assert.match(action, /^[a-z0-9-]+\/[a-z0-9-]+@[0-9a-f]{40}$/);
    assert.ok(comment && /# v\d+/.test(comment), `missing version comment for ${action}`);
  }
});

test("runtime pins, profiles and auth configuration stay immutable and disabled by default", async () => {
  const lock = JSON.parse(await read("infrastructure/runtime/versions.lock.json"));
  const env = await read("infrastructure/runtime/.env.example");
  const compose = await read("infrastructure/runtime/compose.yaml");
  const tunnel = await read("infrastructure/runtime/compose.tunnel.yaml");
  const realm = JSON.parse(await read("infrastructure/runtime/keycloak/realm-proinspect.json"));
  const digest = /@sha256:[a-f0-9]{64}/;

  for (const [key, service] of Object.entries({
    MARIADB_IMAGE: "mariadb", POSTGRES_IMAGE: "postgres", REDIS_IMAGE: "redis",
    MAILPIT_IMAGE: "mailpit", CLOUDFLARED_IMAGE: "cloudflared",
    KEYCLOAK_IMAGE: "keycloak", DOCUMENSO_IMAGE: "documenso"
  })) {
    const match = env.match(new RegExp(`^${key}=(.+)$`, "m"));
    assert.ok(match, `missing ${key} in .env.example`);
    assert.match(match[1], digest);
    if (service === "keycloak") assert.equal(match[1], lock.keycloak.image);
    else if (service === "documenso") assert.equal(match[1], lock.documenso.image);
    else if (service === "mariadb" || service === "redis") assert.equal(match[1], lock.frappe[service]);
    else assert.equal(match[1], lock[service]);
    assert.doesNotMatch(match[1], /:latest$/);
  }
  assert.doesNotMatch(compose + tunnel, /:latest\b/);
  assert.match(compose, /profiles: \["identity"\]/);
  assert.match(compose, /profiles: \["signing"\]/);
  for (const secret of ["KEYCLOAK_ADMIN_PASSWORD", "MARIADB_ROOT_PASSWORD", "POSTGRES_PASSWORD",
    "KEYCLOAK_DB_PASSWORD", "DOCUMENSO_DB_PASSWORD", "DOCUMENSO_NEXTAUTH_SECRET",
    "DOCUMENSO_ENCRYPTION_KEY", "DOCUMENSO_ENCRYPTION_SECONDARY_KEY",
    "DOCUMENSO_SIGNING_PASSPHRASE", "DOCUMENSO_WEBHOOK_SECRET"]) {
    assert.match(env, new RegExp(`^${secret}=GENERATE_LOCALLY$`, "m"));
  }
  const services = compose.split(/\n  (?=\w)/);
  for (const name of ["mariadb", "postgres", "keycloak", "documenso", "redis-cache", "redis-queue"]) {
    const block = services.find((entry) => entry.startsWith(name + ":"));
    assert.ok(block, name);
    assert.equal(block.includes("    ports:"), false, `${name} must not publish ports`);
  }
  const web = realm.clients.find((client) => client.clientId === "proinspect-web");
  assert.equal(web.publicClient, true);
  assert.equal(web.standardFlowEnabled, true);
  assert.equal(web.directAccessGrantsEnabled, false);
  assert.equal(web.attributes["pkce.code.challenge.method"], "S256");
  assert.equal(web.redirectUris.length, 8);
  assert.ok(web.redirectUris.every((uri) => uri.startsWith("https://test") && !uri.includes("*")));
});

test("backup workflow creates checksum manifest and isolated restore tooling exists", async () => {
  const backup = await read("infrastructure/runtime/scripts/backup.sh");
  assert.match(backup, /backup-manifest\.py" write "\$work"/);
  assert.match(backup, /backup-manifest\.py" verify "\$work"/);
  assert.match(backup, /for db in proinspect_keycloak proinspect_documenso; do/);
  assert.match(backup, /pg_dump -U postgres -Fc "\$db"/);
  const restore = await read("infrastructure/runtime/scripts/restore-drill.sh");
  assert.match(restore, /proinspect_keycloak:pi_restore_kc_/);
  assert.match(restore, /proinspect_documenso:pi_restore_doc_/);
  assert.doesNotMatch(restore, /down -v|volume prune/);
});

test("custom Frappe app is included in candidate build inputs and keeps features disabled", async () => {
  const manifest = JSON.parse(await read("infrastructure/frappe/sources.lock.json"));
  const containerfile = await read("infrastructure/frappe/Containerfile");
  const lockPy = await read("infrastructure/frappe/lock.py");
  assert.deepEqual(manifest.localApps.map((app) => app.name), ["proinspect_connect"]);
  assert.equal(manifest.localApps[0].path, "services/frappe/proinspect_connect");
  assert.match(containerfile, /COPY --chown=frappe:0 local-apps \/tmp\/local-apps/);
  assert.match(containerfile, /python3 \/tmp\/lock\.py install-local-apps/);
  assert.match(containerfile, /python3 \/tmp\/lock\.py verify/);
  assert.match(containerfile, /python3 \/tmp\/lock\.py build-apps/);
  assert.match(lockPy, /localApps/);
  const pyproject = await read("services/frappe/proinspect_connect/pyproject.toml");
  assert.match(pyproject, /requires = \["flit_core==3\.12\.0"\]/);
  assert.match(lockPy, /install-local-apps/);
  assert.match(lockPy, /--no-deps/);
  const hooks = await read("services/frappe/proinspect_connect/proinspect_connect/hooks.py");
  const v1 = await read("services/frappe/proinspect_connect/proinspect_connect/api/v1.py");
  const flags = await read("services/frappe/proinspect_connect/proinspect_connect/core/feature_flags.py");
  assert.match(hooks, /app_name = "proinspect_connect"/);
  assert.match(v1, /allow_guest=True/);
  assert.match(v1, /businessFeaturesEnabled": False/);
  assert.match(flags, /False/);
  const verification = spawnSync("python3", ["-m", "compileall", "-q",
    "services/frappe/proinspect_connect"], { encoding: "utf8" });
  if (verification.error?.code !== "ENOENT") assert.equal(verification.status, 0, verification.stderr);
});
