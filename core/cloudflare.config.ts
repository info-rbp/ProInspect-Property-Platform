import { bindings, defineConfig } from "cf/config";
import { developmentHosts } from "../packages/application-registry/index.mjs";

function required(name: string): string {
  const value = process.env[name]?.trim();
  if (!value) throw new Error("Missing Cloudflare resource setting: " + name);
  return value;
}

// Explicit resource identifiers prevent accidental creation or attachment
// to legacy storage. Configure these non-secret values for the development environment.
export default defineConfig({
  worker: {
    name: "proinspect-property-platform",
    entrypoint: "./worker.mjs",
    compatibilityDate: "2026-12-22",
    workersDev: true,
    domains: [...developmentHosts],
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
