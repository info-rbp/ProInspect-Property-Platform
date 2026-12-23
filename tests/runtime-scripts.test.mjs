import test from "node:test";
import assert from "node:assert/strict";
import { mkdtemp, writeFile, readFile } from "node:fs/promises";
import { tmpdir } from "node:os";
import { join } from "node:path";
import { spawnSync } from "node:child_process";

const python = spawnSync("python3", ["--version"]);
const hasPython = python.error?.code !== "ENOENT";
const skip = hasPython ? false : "python3 unavailable";

test("runtime image pins, profiles and realm validation pass", { skip }, () => {
  const result = spawnSync("python3", ["infrastructure/runtime/scripts/validate-pins.py"], { encoding: "utf8" });
  assert.equal(result.status, 0, result.stderr);
  assert.match(result.stdout, /validated/);
});

test("backup manifest detects tampering and restore-check verifies local snapshots", { skip }, async () => {
  const folder = await mkdtemp(join(tmpdir(), "pi-backup-"));
  await writeFile(join(folder, "mariadb.sql.gz"), "synthetic");
  await writeFile(join(folder, "proinspect_keycloak.dump"), "synthetic");
  await writeFile(join(folder, "proinspect_documenso.dump"), "synthetic");
  let result = spawnSync("python3", ["infrastructure/runtime/scripts/backup-manifest.py", "write", folder, "0".repeat(40)], { encoding: "utf8" });
  assert.equal(result.status, 0, result.stderr);
  result = spawnSync("bash", ["infrastructure/runtime/scripts/restore-check.sh", "--local", folder], { encoding: "utf8" });
  assert.equal(result.status, 0, result.stderr);
  await writeFile(join(folder, "mariadb.sql.gz"), "tampered");
  result = spawnSync("bash", ["infrastructure/runtime/scripts/restore-check.sh", "--local", folder], { encoding: "utf8" });
  assert.notEqual(result.status, 0);
  const manifest = JSON.parse(await readFile(join(folder, "manifest.json"), "utf8"));
  assert.equal(manifest.schemaVersion, 1);
  assert.ok(manifest.files.length >= 3);
});

test("runtime shell scripts and Python scripts parse cleanly", { skip }, () => {
  for (const file of ["infrastructure/runtime/scripts/backup.sh",
    "infrastructure/runtime/scripts/restore-check.sh",
    "infrastructure/runtime/scripts/restore-drill.sh",
    "infrastructure/runtime/scripts/capacity.sh",
    "infrastructure/runtime/scripts/init.sh",
    "infrastructure/runtime/scripts/setup-keycloak.sh",
    "infrastructure/runtime/scripts/setup-documenso.sh"]) {
    const result = spawnSync("bash", ["-n", file], { encoding: "utf8" });
    assert.equal(result.status, 0, `${file}: ${result.stderr}`);
  }
  const sh = spawnSync("sh", ["-n", "infrastructure/runtime/database/postgres-init.sh"], { encoding: "utf8" });
  assert.equal(sh.status, 0, sh.stderr);
  const compile = spawnSync("python3", ["-m", "compileall", "-q", "infrastructure/runtime/scripts", "infrastructure/frappe"], { encoding: "utf8" });
  assert.equal(compile.status, 0, compile.stderr);
});
