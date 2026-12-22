# Cloudflare infrastructure

The new Worker `proinspect-property-platform` was provisioned with a non-sensitive foundation handler on 2026-12-22. Its source is in `core/worker.mjs`; Cloudflare CLI configuration is at the repository root. Observability and tracing are enabled. The workers.dev endpoint is enabled for the foundation; preview URLs were disabled at initial deployment.

## Provisioning evidence — 2026-12-22

- A new, empty D1 database was created with an Oceania location hint; its reported running region is OC. A read-only `SELECT 1 AS ok` returned 1 successfully.
- A new Standard R2 bucket was created in OC. The object listing was empty, the managed public domain was disabled and no custom domains were configured.
- Worker settings were updated and read back: `DB` is a D1 binding and `DOCUMENTS` is an R2 binding to the new resources. No existing resources were reused.
- The D1 database count is 10 of 10 under the documented Free plan limit. Further remote database environments require a separately approved capacity decision. Keep development local and do not share this remote database with staging or development.
- R2 Standard free allowances are shared by the account and metered; creation does not guarantee zero ongoing cost. Monitor current storage, billing-period GB-month and operation usage.
- Resource identifiers are held in Cloudflare and deployment configuration, not committed to this public repository. Obtain the exact new resource identifiers from the authorised Cloudflare dashboard.
- These checks confirm control-plane provisioning and direct database/bucket API access, not application-runtime CRUD, database migrations, application authorisation or recovery acceptance.

## Build configuration

The GitHub repository connection is registered with Cloudflare. Automatic deployment remains pending until an authorised build token and production-branch trigger are configured and verified. Do not reuse legacy application build tokens.

Set the following non-secret build-time variables to the exact approved resources for this Worker:

| Variable | Value source |
| --- | --- |
| PROINSPECT_D1_DATABASE_ID | Newly created D1 database UUID |
| PROINSPECT_D1_DATABASE_NAME | Newly created D1 database name |
| PROINSPECT_R2_BUCKET_NAME | Newly created private Standard R2 bucket name |

The configuration fails if a variable is absent; it does not fall back to a legacy database or implicitly allocate another resource. Use explicit IDs and `cf deploy --no-provision` when the toolchain is validated. Never expose credentials to fork builds.

## Remaining setup

1. Review and merge the foundation PR after CI succeeds.
2. Select and pin compatible cf and build-tool dependencies, commit the lockfile, and verify a dry-run build. See https://developers.cloudflare.com/cf/get-started/first-worker/ and https://developers.cloudflare.com/cf/projects/.
3. In Worker Settings > Builds, configure the registered repository, dedicated authorised deployment token, the main branch, repository root, test command, non-secret resource variables and validated deployment command. Disable untrusted branch deployments.
4. Verify a successful Git-triggered build and the deployed version's bindings.
5. Add reviewed technical schema migrations, private document access controls, runtime integration tests and backup/restore evidence before enabling business features.

No custom DNS records were changed. The new remote resources are reserved for the intended platform environment, not for unrestricted test or staging access. No business information or customer files have been loaded.
