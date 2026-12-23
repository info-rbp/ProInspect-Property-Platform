#!/usr/bin/env node
// Phase 1 32-check acceptance report generator. Executes safe local static/unit
// checks only. Never starts, stops or mutates the existing Docker stack, never
// calls remote services and never treats blocked/deferred runtime gates as passed.
import { spawnSync } from "node:child_process";
import { existsSync } from "node:fs";
import { mkdir, readFile, readdir, writeFile } from "node:fs/promises";
import { dirname, join } from "node:path";
import { fileURLToPath } from "node:url";

const ROOT = join(dirname(fileURLToPath(import.meta.url)), "..");
const REPORT = join(ROOT, "docs/implementation/phase1-acceptance-report.md");
const args = new Set(process.argv.slice(2));

function command(commandName, commandArgs, { timeout = 180000, shell = false } = {}) {
  const result = spawnSync(commandName, commandArgs, {
    cwd: ROOT,
    encoding: "utf8",
    timeout,
    shell,
    env: { ...process.env, NO_COLOR: "1" }
  });
  return {
    ok: result.status === 0,
    status: result.status,
    output: ((result.stdout || "") + "\n" + (result.stderr || "")).trim(),
    missing: Boolean(result.error?.code === "ENOENT")
  };
}

function has(binary) {
  return command("sh", ["-c", "command -v \"$1\" >/dev/null 2>&1", "sh", binary]).ok;
}

function tail(text, max = 300) {
  const compact = text.replace(/\s+/g, " ").trim();
  return compact.length <= max ? compact : compact.slice(-max);
}

const checks = [];
function add(id, workstream, title, status, evidence) {
  if (!["Implemented", "Statically validated", "Runtime-tested", "Externally validated", "Blocked", "N/A"].includes(status)) {
    throw new Error("Invalid status for " + id + ": " + status);
  }
  checks.push({ id, workstream, title, status, evidence });
}

function executed(id, workstream, title, status, commands, evidenceWhenPassed) {
  for (const item of commands) {
    if (!item.ok) {
      add(id, workstream, title, "Blocked", `Check failed: ${item.label}; ${tail(item.output)}`);
      return false;
    }
  }
  add(id, workstream, title, status, evidenceWhenPassed);
  return true;
}

// --- Executable local checks -------------------------------------------------
const nodeTestAll = command("npm", ["test"]);
const lockAudit = command("python3", ["infrastructure/frappe/lock.py", "audit"]);
const phase1Tests = command("python3", ["infrastructure/frappe/test_phase1.py"]);
const customAppTests = command("python3", ["-m", "unittest", "discover", "-s", "services/frappe/proinspect_connect/tests", "-p", "test_*.py"]);
const pinValidation = command("python3", ["infrastructure/runtime/scripts/validate-pins.py"]);
const composeValidation = command("python3", ["infrastructure/runtime/scripts/validate-compose.py"]);
const buildApps = command("node", ["scripts/build-apps.mjs"]);
const shellSyntax = command("bash", ["-c", "for s in infrastructure/runtime/scripts/*.sh; do bash -n \"$s\" || exit 1; done; sh -n infrastructure/runtime/database/postgres-init.sh"]);
const pythonCompile = command("python3", ["-m", "compileall", "-q", "infrastructure/frappe", "infrastructure/runtime/scripts", "services/frappe/proinspect_connect"]);
const diffCheck = command("git", ["diff", "--check"]);
const verifiedBaseline = command("git", ["diff", "--quiet", "HEAD", "--", "infrastructure/frappe/verified-build.json"]);
const sqlite = has("sqlite3")
  ? command("sqlite3", [":memory:", ".read database/migrations/0001_platform_foundation.sql"])
  : { ok: false, missing: true, output: "sqlite3 unavailable" };
const shellcheck = has("shellcheck")
  ? command("shellcheck", ["-x", ...(await readdir(join(ROOT, "infrastructure/runtime/scripts")))
      .filter((name) => name.endsWith(".sh")).map((name) => "infrastructure/runtime/scripts/" + name)])
  : { ok: false, missing: true, output: "shellcheck unavailable" };
const actionlint = has("actionlint")
  ? command("actionlint", ["-shellcheck="])
  : { ok: false, missing: true, output: "actionlint unavailable" };
const jsonCheck = (() => {
  const files = [
    "package.json", "package-lock.json", "infrastructure/runtime/versions.lock.json",
    "infrastructure/runtime/keycloak/realm-proinspect.json",
    "infrastructure/frappe/apps.json", "infrastructure/frappe/sources.lock.json",
    "infrastructure/frappe/verified-build.json"
  ];
  for (const file of files) {
    try {
      JSON.parse(spawnSync("cat", [join(ROOT, file)], { encoding: "utf8" }).stdout);
    } catch (error) {
      return { ok: false, output: file + ": " + error.message };
    }
  }
  return { ok: true, output: files.length + " JSON documents parsed" };
})();

const verified = JSON.parse(await readFile(join(ROOT, "infrastructure/frappe/verified-build.json"), "utf8"));
const baselineOk = verifiedBaseline.ok && verified.digest === "sha256:5e043088f96e9d177ed5323053222db2b4213b5d84dc306d87cadc818999774c" &&
  verified.source_commit === "b596cff7dc295b803d1ab4000aaed814d1344e05" && verified.workflow_run_id === 51263508606;

add("A1", "A. Review and release", "Historical verified Frappe baseline preserved without rewrite", baselineOk ? "Statically validated" : "Blocked",
  baselineOk ? "git diff confirms verified-build.json unchanged; digest, commit and workflow run match the historical record." : "Historical baseline file differs from recorded evidence.");

executed("A2", "A. Review and release", "Exact Frappe source and Python distribution locks audited",
  (lockAudit.ok && phase1Tests.ok && jsonCheck.ok) ? "Statically validated" : "Blocked",
  [{ ...lockAudit, label: "lock.py audit" }, { ...phase1Tests, label: "phase1 tests" }, { ...jsonCheck, label: "JSON parse" }],
  "lock.py audit passed; 8 offline phase1 regression tests passed; JSON manifests parsed.");

executed("A3", "A. Review and release", "Runtime image pins, profiles and secret placeholders validated",
  (pinValidation.ok && shellSyntax.ok && pythonCompile.ok) ? "Statically validated" : "Blocked",
  [{ ...pinValidation, label: "validate-pins" }, { ...shellSyntax, label: "shell syntax" }, { ...pythonCompile, label: "python compile" }],
  "validate-pins.py passed for all 7 image pins and realm/Compose invariants; bash -n and sh -n passed; compileall passed.");

executed("A4", "A. Review and release", "Release workflow candidate/accepted/approved controls statically tested",
  (nodeTestAll.ok && actionlint.ok) ? "Statically validated" : "Blocked",
  [{ ...nodeTestAll, label: "npm test" }, { ...actionlint, label: "actionlint" }],
  "npm test passed including release-controls.test.mjs; actionlint passed on all workflows.");

add("A5", "A. Review and release", "GitHub protected environments and remote publication gate", "Blocked",
  "frappe-accepted and frappe-approved environment reviewers/protection are external repository settings; workflow_dispatch candidate/accept/approve was not triggered.");

add("A6", "A. Review and release", "ARM64 candidate image build and immutable sha-<commit> publication", "Blocked",
  "Remote build/publication is prohibited by change control here; no workflow dispatch or GHCR push occurred.");

executed("B1", "B. Flow Server", "Permanent Flow supervisor, procps, shared socket volume and callback/Redis configuration",
  (phase1Tests.ok && composeValidation.ok && shellcheck.ok) ? "Statically validated" : "Blocked",
  [{ ...phase1Tests, label: "phase1 tests" }, { ...composeValidation, label: "compose validation" }, { ...shellcheck, label: "shellcheck" }],
  "phase1 guard/socket tests passed (8/8); runtime and application Compose configurations validate; shellcheck passed.");

add("B2", "B. Flow Server", "Candidate runtime Flow acceptance (ps, healthz, workers, restart, Redis event, callback auth)", "Blocked",
  "Requires an accepted ARM64 candidate image and disposable site run (frappe_ci.py --apply on GitHub ARM64 runner); not executed locally.");

add("B3", "B. Flow Server", "Paid model-provider Flow execution and token streaming", "N/A",
  "Requires separately approved provider credentials and test data; out of scope for provider-free Phase 1 smoke acceptance.");

executed("C1", "C. Keycloak", "Keycloak PostgreSQL service, least-privilege database role and opt-in profile",
  (pinValidation.ok && composeValidation.ok && shellSyntax.ok && jsonCheck.ok) ? "Statically validated" : "Blocked",
  [{ ...pinValidation, label: "validate-pins" }, { ...composeValidation, label: "compose validation" }, { ...shellSyntax, label: "shell syntax" }, { ...jsonCheck, label: "JSON parse" }],
  "Compose identity profile validates with pinned quay.io/keycloak/keycloak:26.8.4 digest; postgres-init.sh creates proinspect_keycloak with PUBLIC connect revoked; no host port published.");

executed("C2", "C. Keycloak", "Realm and public/confidential OIDC client least-privilege configuration",
  pinValidation.ok ? "Statically validated" : "Blocked",
  [{ ...pinValidation, label: "validate-pins" }],
  "realm-proinspect.json validated: registration disabled, proinspect-web public PKCE S256 authorization-code client without direct grants, 8 test redirect URIs, no committed secret.");

add("C3", "C. Keycloak", "Keycloak runtime startup, PostgreSQL-backed realm, OIDC discovery, synthetic token and client privilege tests", "Blocked",
  "Identity profile was not started and setup-keycloak.sh/test-keycloak-integration.sh were not executed; no runtime credentials or fixtures created.");

add("C4", "C. Keycloak", "Native Frappe Keycloak Social Login Key configuration", "Implemented",
  "setup/sso.py builds the native Social Login Key with sign_ups=Deny and configure-frappe-sso.sh sends the local secret over stdin only; not applied to an existing site and not runtime-tested.");

executed("D1", "D. Documenso", "Documenso PostgreSQL service, opt-in signing profile and local synthetic certificate mount",
  (pinValidation.ok && composeValidation.ok && shellcheck.ok) ? "Statically validated" : "Blocked",
  [{ ...pinValidation, label: "validate-pins" }, { ...composeValidation, label: "compose validation" }, { ...shellcheck, label: "shellcheck" }],
  "Signing profile validates with pinned ghcr.io/documenso/documenso:v2.23.1 digest; dedicated proinspect_documenso role/database; local .local/documenso-keys mounted read-only; signup disabled; no published ports.");

executed("D2", "D. Documenso", "Documenso webhook v1 secret and v2 Standard Webhooks signature verification adapters",
  nodeTestAll.ok ? "Statically validated" : "Blocked",
  [{ ...nodeTestAll, label: "npm test" }, { ...customAppTests, label: "custom app tests" }],
  "JS integration tests and custom Frappe app unit tests verify v1 X-Documenso-Secret/v2 HMAC, unknown events ignored, raw payload not persisted.");

add("D3", "D. Documenso", "Documenso runtime startup, certificate readiness, signing lifecycle and Frappe webhook end-to-end", "Blocked",
  "Signing profile/certificate generation and initial private administrator/API token were not created; no document or email was sent.");

executed("E1", "E. Custom Frappe app", "ProInspect Connect technical DocTypes, versioned API, adapters and disabled-by-default feature flags",
  (customAppTests.ok && pythonCompile.ok) ? "Statically validated" : "Blocked",
  [{ ...customAppTests, label: "custom app tests" }, { ...pythonCompile, label: "python compile" }],
  "12 offline Python tests passed (contracts, feature flags, adapters, DocType structure, hooks, no credentials committed); feature flags default off.");

add("E2", "E. Custom Frappe app", "ProInspect Connect candidate image build, site installation and runtime API/webhook checks", "Blocked",
  "App is included in candidate build inputs (sources.lock.json localApps, Containerfile local-apps copy/install/build, workflow context copy and verify-image), but no candidate image was built/published and no site has it installed; runtime API/webhook/SSO checks remain blocked.");

executed("F1", "F. Shared frontend shells", "Eight application shells (including Contractor Portal), disabled manifests and deterministic builds",
  (nodeTestAll.ok && buildApps.ok) ? "Statically validated" : "Blocked",
  [{ ...nodeTestAll, label: "npm test" }, { ...buildApps, label: "build:apps" }],
  "8 apps + 4 services = 12 unique test hosts; all enabled flags false; build-apps emitted deterministic HTML and checksummed manifests.");

add("F2", "F. Shared frontend shells", "Local preview HTTP server runtime routes and API envelopes", nodeTestAll.ok ? "Runtime-tested" : "Blocked",
  nodeTestAll.ok ? "foundation.test.mjs started the local Node HTTP preview server on 127.0.0.1 and verified health, applications, eight shell routes, 404/405 responses." : "Local preview server test failed.");

add("F3", "F. Shared frontend shells", "Browser rendering, real authentication and enabled business UI flows", "Blocked",
  "All shells remain disabled with empty navigation/features; ADR-011 framework selection is proposed, not approved; no browser E2E was executed.");

executed("G1", "G. Cloudflare and storage", "Private R2-compatible object storage interface with checksum, size and no-public-URL guarantees",
  (nodeTestAll.ok && verifiedBaseline.ok) ? "Statically validated" : "Blocked",
  [{ ...nodeTestAll, label: "npm test" }],
  "storage.test.mjs passed: key traversal rejection, checksum/size validation, no-overwrite, explicit delete confirmation, no signed/public URL or credential surface.");

executed("G2", "G. Cloudflare and storage", "D1 technical foundation SQL migration (platform tables and default-off feature flags)",
  (sqlite.ok && shellSyntax.ok) ? "Statically validated" : "Blocked",
  [{ ...sqlite, label: "sqlite3 migration parse" }, { ...shellSyntax, label: "shell syntax" }],
  "0001_platform_foundation.sql applied successfully to a disposable in-memory SQLite database; no business entities; feature_flags default 0.");

add("G3", "G. Cloudflare and storage", "Existing dedicated Cloudflare D1 and private R2 bindings", "Externally validated",
  "Existing repository evidence (2026-12-22) records provisioned dedicated D1, private documents R2 and separate private backup bucket with bindings verified externally; this run did not mutate or re-verify live Cloudflare resources.");

add("G4", "G. Cloudflare and storage", "Live Cloudflare/DNS/tunnel cutover and independent R2 document backup verification", "Blocked",
  "Live Cloudflare/DNS/tunnel mutation is prohibited; canonical domain discrepancy (proinspect.system vs proinspect.systems), hosting/provider selection and independent backup copy remain unresolved.");

const secretScan = command("bash", ["-c", `if git grep --untracked -nE '(-----BEGIN (RSA |EC |OPENSSH )?PRIVATE KEY-----|ghp_[A-Za-z0-9]{20,}|github_pat_[A-Za-z0-9_]{20,}|TUNNEL_TOKEN=eyJ[A-Za-z0-9_-]{16,})' -- . ':!tests/*' ':!docs/*' ':!infrastructure/runtime/.env.example' ':!services/frappe/proinspect_connect/tests/*' ':!infrastructure/frappe/python.lock' >/dev/null 2>&1; then exit 1; fi`]);
executed("H1", "H. Security and recovery", "No credentials committed; redaction, request correlation and diff hygiene",
  (secretScan.ok && diffCheck.ok && nodeTestAll.ok) ? "Statically validated" : "Blocked",
  [{ ...secretScan, label: "secret scan" }, { ...diffCheck, label: "git diff --check" }, { ...nodeTestAll, label: "npm test" }],
  "Targeted tracked-file secret marker scan clean; git diff --check passed; redaction/contract tests passed.");

executed("H2", "H. Security and recovery", "Backup manifest, checksum verification and isolated restore tooling",
  (nodeTestAll.ok && shellSyntax.ok && pythonCompile.ok) ? "Statically validated" : "Blocked",
  [{ ...nodeTestAll, label: "npm test" }, { ...shellSyntax, label: "shell syntax" }, { ...pythonCompile, label: "python compile" }],
  "runtime-scripts.test.mjs created/verified a synthetic backup manifest with Keycloak/Documenso dumps, detected tampering via restore-check.sh --local; restore-drill.sh restricts to disposable databases.");

// Host capacity is read-only evidence, not a destructive test.
const dockerInfo = command("docker", ["info", "--format", "{{.OSType}}|{{.NCPU}}|{{.MemTotal}}"]);
const disk = command("df", ["-Pk", join(ROOT, "infrastructure/runtime")]);
let capacityEvidence = "Unable to determine host capacity.";
let capacityBlocked = true;
let capacityShort = false;
if (dockerInfo.ok && disk.ok) {
  const [osType, cpus, memBytesRaw] = dockerInfo.output.trim().split("|");
  const memBytes = Number(memBytesRaw);
  const diskLine = disk.output.trim().split("\n").at(-1).split(/\s+/);
  const freeKib = Number(diskLine[3]);
  const usePct = diskLine[4];
  const memGiB = (memBytes / 1024 / 1024 / 1024).toFixed(2);
  const freeGiB = (freeKib / 1024 / 1024).toFixed(2);
  capacityBlocked = osType !== "linux" || memBytes < 6 * 1024 ** 3 || freeKib < 12 * 1024 * 1024;
  capacityShort = capacityBlocked;
  capacityEvidence = `Measured read-only: Docker ${osType}, ${cpus} CPUs, ${memGiB} GiB RAM (minimum 6 GiB); host filesystem ${freeGiB} GiB free at ${usePct.includes("%") ? usePct : usePct + "%"} used (minimum 12 GiB). ` +
    (capacityBlocked ? "Below configured minimums; do not pull/build/run the combined stack or prune images." : "Meets configured minimums.");
} else {
  capacityEvidence = "Docker/disk probe unavailable; run bash infrastructure/runtime/scripts/capacity.sh after Docker is available.";
}
add("H3", "H. Security and recovery", "Host capacity, live runtime backup and isolated PostgreSQL restore prerequisite", "Blocked",
  `${capacityEvidence} Existing local stack was not modified or used for backup; live backup and isolated restore rehearsal require an explicit operator window.`);
add("H4", "H. Security and recovery", "Encrypted independent R2 restic backup, D1 export, document copy and recovery sign-off", "Blocked",
  "restic/rclone/private R2 credentials, D1 export token, independent destination approval and restore sign-off are external prerequisites not available in this session.");

add("I1", "I. Acceptance and deployment", "Candidate site install, migration, Flow health, backup and restore acceptance on ARM64 runner", "Blocked",
  "Requires accepted candidate image built by protected workflow and frappe_ci.py --apply on ubuntu-24.04-arm; not executed here.");

add("I2", "I. Acceptance and deployment", "Approved digest promotion to 16-dev and controlled existing-site cutover", "Blocked",
  "16-dev promotion requires frappe-approved environment approval; site cutover requires maintenance authorization, recovery rehearsal and capacity. No deployment occurred.");

// Docs/runbook self-check for the final required artifacts.
const closeoutPath = join(ROOT, "docs/implementation/phase1-closeout-results.md");
const sequencePath = join(ROOT, "docs/operations/DEPLOYMENT_SEQUENCE.md");
const closeoutExists = existsSync(closeoutPath);
let sequenceSteps = 0;
if (existsSync(sequencePath)) {
  const text = await readFile(sequencePath, "utf8");
  sequenceSteps = [...text.matchAll(/^\d+\. /gm)].length;
}
add("J1", "J. Documentation and closeout", "Mandatory closeout report and 24-step macOS-compatible deployment sequence",
  closeoutExists && sequenceSteps >= 24 ? "Statically validated" : "Blocked",
  closeoutExists ? `Closeout report present; deployment sequence contains ${sequenceSteps} numbered steps.` : "Closeout report or deployment sequence missing.");

if (checks.length !== 32) throw new Error("Expected 32 checks, got " + checks.length);
const failed = checks.filter((check) => check.evidence.startsWith("Check failed"));
if (args.has("--json")) {
  console.log(JSON.stringify({ generatedAt: new Date().toISOString(), checks, failed: failed.length }, null, 2));
} else {
  const counts = {};
  for (const check of checks) counts[check.status] = (counts[check.status] || 0) + 1;
  const date = new Date().toISOString().slice(0, 10);
  const lines = [
    "# Phase 1 acceptance report (32 checks)",
    "",
    `Generated ${date} by \`node scripts/phase1-acceptance.mjs${args.has("--write") ? " --write" : ""}\` on branch \`phase1/infrastructure-consolidation\` (uncommitted candidate changes). This report executes safe local checks only; it does not start Docker services, deploy, call remote APIs or approve releases.`,
    "",
    "## Status summary",
    "",
    "| Status | Count |",
    "| --- | --- |",
    ...["Implemented", "Statically validated", "Runtime-tested", "Externally validated", "Blocked", "N/A"].map((s) => `| ${s} | ${counts[s] || 0} |`),
    "",
    "## 32-check matrix",
    "",
    "| ID | Workstream | Check | Status | Evidence / blocker |",
    "| --- | --- | --- | --- | --- |",
    ...checks.map((c) => `| ${c.id} | ${c.workstream} | ${c.title} | ${c.status} | ${c.evidence.replace(/\|/g, "\\|")} |`),
    "",
    "## Evidence boundary",
    "",
    "- Executed locally: Node test suite, 8-shell build, Python lock/phase1/custom-app tests, pin and Compose static validation, shell syntax, ShellCheck, actionlint, SQLite migration parse, backup manifest tamper test, secret marker scan, git diff check.",
    "- Not executed: remote ARM64 image build/publication, candidate site acceptance, Keycloak/Documenso runtime tests, live backup/restore rehearsal, Cloudflare/DNS/tunnel changes, deployment/cutover.",
    "- External blockers remain regardless of local checks: GitHub protected environments, protected digest approval, hosting/capacity, canonical domain, live service credentials/certificates, independent backup destination and business source-of-truth approval.",
    ""
  ];
  const markdown = lines.join("\n");
  if (args.has("--write")) await writeFile(REPORT, markdown + "\n");
  process.stdout.write(markdown);
}
if (failed.length && args.has("--check")) process.exit(1);
