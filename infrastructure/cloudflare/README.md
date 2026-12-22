# Cloudflare infrastructure

The new Worker `proinspect-property-platform` was provisioned with a minimal non-sensitive foundation handler on 2026-12-22. Its source is in `core/worker.mjs`; the initial Cloudflare CLI configuration is at the root. Observability and tracing are enabled. The workers.dev endpoint is enabled for the foundation; preview URLs are disabled at the initial deployment.

The GitHub repository connection has been registered with Cloudflare. Automatic deployment is NOT active until an authorised build token and production-branch trigger are configured and verified. Do not reuse legacy application build tokens.

## Remaining setup

1. Review and merge the foundation PR after CI succeeds.
2. Use the documented Cloudflare CLI setup for a new Worker project; select and pin compatible cf and build-tool dependencies, commit the lockfile, verify the config and run a dry-run build before activating automatic deployment. See https://developers.cloudflare.com/cf/get-started/first-worker/ and https://developers.cloudflare.com/cf/projects/.
3. In the Worker dashboard, Settings > Builds, connect the registered GitHub repository, create/select a dedicated authorised deployment token and configure the production branch as main. Use the repository root, run npm test before deployment, and use the verified cf deployment command. Disable untrusted branch deployments; do not expose credentials to fork builds.
4. Verify a successful Git-triggered build and deployed version before declaring automatic deployment operational.

No custom DNS records, D1, R2 or other bindings have been changed or created in this step. No live business features or personal information may be exposed through the Worker until Phase 1 acceptance. Do not put credentials or private resource configuration in this public repository.
