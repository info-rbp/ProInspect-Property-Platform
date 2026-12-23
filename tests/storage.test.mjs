import test from "node:test";
import assert from "node:assert/strict";
import { createMemoryBucket, createPrivateObjectStore, sha256Hex } from "../packages/storage/index.mjs";

test("private object store validates keys, checksums, sizes and no-overwrite", async () => {
  const store = createPrivateObjectStore({ bucket: createMemoryBucket(), maxBytes: 1024 });
  const body = "synthetic document";
  const checksum = await sha256Hex(new TextEncoder().encode(body));
  const metadata = await store.put("tenant-ref/2026/doc-1.txt", body, {
    contentType: "text/plain", expectedSha256: checksum, classification: "private"
  });
  assert.equal(metadata.sha256, checksum);
  assert.equal(metadata.private, undefined);
  await assert.rejects(() => store.put("tenant-ref/2026/doc-1.txt", body, { contentType: "text/plain" }), /exists/);
  await assert.rejects(() => store.put("tenant-ref/../escape.txt", body), /traversal/);
  await assert.rejects(() => store.put("/absolute/key.txt", body), /Invalid/);
  await assert.rejects(() => store.put("a/b.txt", "x".repeat(2048)), /maximum/);
  await assert.rejects(() => store.put("a/c.txt", body, { expectedSha256: "0".repeat(64) }), /checksum/);
  const head = await store.head("tenant-ref/2026/doc-1.txt");
  assert.equal(head.sha256, checksum);
  assert.equal(head.classification, "private");
  await assert.rejects(() => store.remove("tenant-ref/2026/doc-1.txt"), /confirmation/);
  const list = await store.list({ prefix: "tenant-ref/2026" });
  assert.equal(list.objects.length, 1);
});

test("object store has no public URL or credential exposure surface", () => {
  const store = createPrivateObjectStore({ bucket: createMemoryBucket(), maxBytes: 10 });
  assert.equal(store.private, true);
  assert.equal("getPublicUrl" in store, false);
  assert.equal("createSignedUrl" in store, false);
  assert.equal(JSON.stringify(Object.keys(store)).includes("token"), false);
});
