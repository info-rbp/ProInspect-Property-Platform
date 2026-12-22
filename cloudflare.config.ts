import { bindings, defineConfig } from "cf/config";

function required(name: string): string {
  const value = process.env[name]?.trim();
  if (!value) throw new Error("Missing Cloudflare resource setting: " + name);
  return value;
}

// Explicit resource identifiers prevent accidental creation or attachment
// to legacy storage. Configure these non-secret values per environment.
export default defineConfig({
  worker: {
    name: "proinspect-property-platform",
    entrypoint: "./core/worker.mjs",
    compatibilityDate: "2026-12-22",
    workersDev: true,
    observability: {
      enabled: true,
      traces: { enabled: true }
    },
    env: {
      DB: bindings.d1({
        id: required("PROINSPECT_D1_DATABASE_ID"),
        name: required("PROINSPECT_D1_DATABASE_NAME")
      }),
      DOCUMENTS: bindings.r2({
        name: required("PROINSPECT_R2_BUCKET_NAME")
      })
    }
  }
});
