# Local lite development

The local workstation is used for editing, unit tests, static builds and a loopback preview. The backend runs on Cloudflare (see [CLOUD_FIRST_ARCHITECTURE.md](../architecture/CLOUD_FIRST_ARCHITECTURE.md)). Docker, Frappe and Keycloak are not required locally.

## Requirements

- macOS with Node `>=22.19.0 <23` (the engine pin in `package.json`).
- About 8 GiB RAM and limited disk. Do not run the Frappe or Keycloak stacks locally.

## Commands

```sh
npm ci                 # install locked dependencies
npm test               # unit and contract tests
npm run build:apps     # static shell build (no secrets required)
npm run dev            # loopback preview on 127.0.0.1 (PORT defaults to 8787)
```

`npm run build` and `npm run deploy:check` need the three `PROINSPECT_*` resource values. Use synthetic values for local checks only; see [CLOUDFLARE_DEPLOYMENT.md](CLOUDFLARE_DEPLOYMENT.md).

## Local preview

`npm run dev` serves the foundation index and the shells on loopback only. Shells show the "Technical shell only" notice and disabled feature panel. The preview does not connect to D1, R2, Keycloak, Frappe or Documenso.

## Secrets

Local secrets under `infrastructure/runtime/.local/` must never be committed. Check with `git status` before each commit. Use synthetic data only.

## Node version

Local Node v24 passes the test suite but is not the engine pin. Use Node 22 (for example through `nvm`) before a deployment or PR is claimed as verified against the pinned runtime.
