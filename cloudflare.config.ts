import { defineConfig } from "cf/config";

export default defineConfig({
  worker: {
    name: "proinspect-property-platform",
    entrypoint: "./core/worker.mjs",
    compatibilityDate: "2026-12-22",
    workersDev: true,
    observability: {
      enabled: true,
      traces: { enabled: true }
    }
  }
});
