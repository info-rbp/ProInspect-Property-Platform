# GitHub automatic deployment — Cloudflare Workers Builds

Target: the new `proinspect-property-platform` Worker only. Repository: `info-rbp/ProInspect-Property-Platform`. The GitHub repository connection, main branch trigger and user-selected build credential are configured in Cloudflare. Automatic builds are enabled; branch previews are disabled. The first successful Git-triggered deployment is pending. The selected token is an existing build token; dedicated token isolation remains recommended. No credential is stored in GitHub source.

## Before enabling production builds
- Review PR #1 and require Foundation CI and Worker Build Check to succeed. Generate and commit the npm lockfile using the pinned dependencies; replace the bootstrap install fallback with npm ci.
- Keep the repo public-safe. Configure main branch protection and required checks.
- Use Node.js 22.19.0 or newer within the 22.x line.
- Confirm the actual Cloudflare Free usage limits and the two dedicated storage bindings. Do not create new resources as part of a build.

## Cloudflare Settings > Builds
- Repository: info-rbp/ProInspect-Property-Platform
- Production branch: main
- Root directory: repository root; npm workspace scripts explicitly target core/
- Build command: npm test && npm run build && npm run deploy:check
- Deploy command: npm run deploy
- Non-production branch builds: disabled initially
- Build token: user-selected existing Cloudflare build credential; migrate to a dedicated least-privilege credential when available. Keep credentials in Cloudflare, not source control.
- Build-time environment variables: PROINSPECT_D1_DATABASE_ID, PROINSPECT_D1_DATABASE_NAME, PROINSPECT_R2_BUCKET_NAME. Set the exact dedicated resource values from the Cloudflare dashboard. Do not substitute CI dummy values.
- NODE_VERSION: 22.19.0 or later within 22.x, if required by the build image.

The build-only GitHub workflow uses synthetic resource IDs and no deployment credentials. Production deployment is deliberately not attempted by GitHub Actions. Cloudflare Workers Builds should be the only automatic deployment authority, and the deploy script uses --no-provision.

## Acceptance
1. Verify a successful Cloudflare build triggered by a reviewed commit merged to main.
2. Confirm the deployed Worker version is associated with that commit.
3. Verify /api/v1/health and both Worker bindings remain connected to the dedicated resources.
4. Record deployment evidence in the phase register. Do not claim automatic deployment is operational before these checks.
