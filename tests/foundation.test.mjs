import test from "node:test";
import assert from "node:assert/strict";
import { readFile } from "node:fs/promises";
import { applications, services } from "../packages/application-registry/index.mjs";
import { foundationHealth } from "../core/index.mjs";
import { createPreviewServer } from "../scripts/dev.mjs";

test("seven unique, disabled module boundaries with matching manifests", async()=>{
  assert.equal(applications.length,7);
  assert.equal(new Set(applications.map(a=>a.id)).size,7);
  assert.equal(new Set(applications.map(a=>a.hostname)).size,7);
  assert.equal(new Set([...applications.map(a=>a.hostname),...Object.values(services)]).size,11);
  for (const host of Object.values(services)) assert.match(host, /^test-[a-z]+\.proinspect\.systems$/);
  for(const a of applications){
    assert.equal(a.enabled,false);
    assert.match(a.hostname,/^test(?:-[a-z]+)?\.proinspect\.systems$/);
    const manifest=JSON.parse(await readFile(new URL("../apps/"+a.id+"/app.json",import.meta.url),"utf8"));
    assert.deepEqual(manifest,a);
  }
});
test("health explicitly describes local and unconfigured state",()=>{
  assert.equal(foundationHealth().deployed,false);
  assert.equal(foundationHealth().authentication,"not-implemented");
  assert.equal(foundationHealth().integrations,"not-configured");
});
test("local preview routes and explicit disabled application metadata",async(t)=>{
  const server=createPreviewServer();
  await new Promise((resolve,reject)=>{server.once("error",reject);server.listen(0,"127.0.0.1",resolve)});
  t.after(()=>new Promise(resolve=>server.close(resolve)));
  const base="http://127.0.0.1:"+server.address().port;
  assert.equal((await fetch(base)).status,200);
  const health=await (await fetch(base+"/api/v1/health")).json();
  assert.deepEqual(health,foundationHealth());
  const registry=await (await fetch(base+"/api/v1/applications")).json();
  assert.equal(registry.length,7);
  for(const app of registry){
    assert.equal(app.enabled,false);
    const response=await fetch(base+"/apps/"+app.id);
    assert.equal(response.status,200);
    assert.match(await response.text(),/Local technical scaffold only/);
  }
  assert.equal((await fetch(base+"/unknown")).status,404);
  assert.equal((await fetch(base+"/api/v1/health",{method:"POST"})).status,405);
});
