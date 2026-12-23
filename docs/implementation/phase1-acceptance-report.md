# Phase 1 acceptance report (32 checks)

Generated 2026-12-23 by `node scripts/phase1-acceptance.mjs --write` on branch `phase1/infrastructure-consolidation` (uncommitted candidate changes). This report executes safe local checks only; it does not start Docker services, deploy, call remote APIs or approve releases.

## Status summary

| Status | Count |
| --- | --- |
| Implemented | 1 |
| Statically validated | 16 |
| Runtime-tested | 1 |
| Externally validated | 1 |
| Blocked | 12 |
| N/A | 1 |

## 32-check matrix

| ID | Workstream | Check | Status | Evidence / blocker |
| --- | --- | --- | --- | --- |
| A1 | A. Review and release | Historical verified Frappe baseline preserved without rewrite | Statically validated | git diff confirms verified-build.json unchanged; digest, commit and workflow run match the historical record. |
| A2 | A. Review and release | Exact Frappe source and Python distribution locks audited | Statically validated | lock.py audit passed; 6 offline phase1 regression tests passed; JSON manifests parsed. |
| A3 | A. Review and release | Runtime image pins, profiles and secret placeholders validated | Statically validated | validate-pins.py passed for all 7 image pins and realm/Compose invariants; bash -n and sh -n passed; compileall passed. |
| A4 | A. Review and release | Release workflow candidate/accepted/approved controls statically tested | Statically validated | npm test passed including release-controls.test.mjs; actionlint passed on all workflows. |
| A5 | A. Review and release | GitHub protected environments and remote publication gate | Blocked | frappe-accepted and frappe-approved environment reviewers/protection are external repository settings; workflow_dispatch candidate/accept/approve was not triggered. |
| A6 | A. Review and release | ARM64 candidate image build and immutable sha-<commit> publication | Blocked | Remote build/publication is prohibited by change control here; no workflow dispatch or GHCR push occurred. |
| B1 | B. Flow Server | Permanent Flow supervisor, procps, shared socket volume and callback/Redis configuration | Statically validated | phase1 guard/socket tests passed (6/6); runtime and application Compose configurations validate; shellcheck passed. |
| B2 | B. Flow Server | Candidate runtime Flow acceptance (ps, healthz, workers, restart, Redis event, callback auth) | Blocked | Requires an accepted ARM64 candidate image and disposable site run (frappe_ci.py --apply on GitHub ARM64 runner); not executed locally. |
| B3 | B. Flow Server | Paid model-provider Flow execution and token streaming | N/A | Requires separately approved provider credentials and test data; out of scope for provider-free Phase 1 smoke acceptance. |
| C1 | C. Keycloak | Keycloak PostgreSQL service, least-privilege database role and opt-in profile | Statically validated | Compose identity profile validates with pinned quay.io/keycloak/keycloak:26.8.4 digest; postgres-init.sh creates proinspect_keycloak with PUBLIC connect revoked; no host port published. |
| C2 | C. Keycloak | Realm and public/confidential OIDC client least-privilege configuration | Statically validated | realm-proinspect.json validated: registration disabled, proinspect-web public PKCE S256 authorization-code client without direct grants, 8 test redirect URIs, no committed secret. |
| C3 | C. Keycloak | Keycloak runtime startup, PostgreSQL-backed realm, OIDC discovery, synthetic token and client privilege tests | Blocked | Identity profile was not started and setup-keycloak.sh/test-keycloak-integration.sh were not executed; no runtime credentials or fixtures created. |
| C4 | C. Keycloak | Native Frappe Keycloak Social Login Key configuration | Implemented | setup/sso.py builds the native Social Login Key with sign_ups=Deny and configure-frappe-sso.sh sends the local secret over stdin only; not applied to an existing site and not runtime-tested. |
| D1 | D. Documenso | Documenso PostgreSQL service, opt-in signing profile and local synthetic certificate mount | Statically validated | Signing profile validates with pinned ghcr.io/documenso/documenso:v2.23.1 digest; dedicated proinspect_documenso role/database; local .local/documenso-keys mounted read-only; signup disabled; no published ports. |
| D2 | D. Documenso | Documenso webhook v1 secret and v2 Standard Webhooks signature verification adapters | Statically validated | JS integration tests and custom Frappe app unit tests verify v1 X-Documenso-Secret/v2 HMAC, unknown events ignored, raw payload not persisted. |
| D3 | D. Documenso | Documenso runtime startup, certificate readiness, signing lifecycle and Frappe webhook end-to-end | Blocked | Signing profile/certificate generation and initial private administrator/API token were not created; no document or email was sent. |
| E1 | E. Custom Frappe app | ProInspect Connect technical DocTypes, versioned API, adapters and disabled-by-default feature flags | Statically validated | 12 offline Python tests passed (contracts, feature flags, adapters, DocType structure, hooks, no credentials committed); feature flags default off. |
| E2 | E. Custom Frappe app | ProInspect Connect candidate image inclusion, site installation and runtime API/webhook checks | Blocked | App is staged outside the historical and current candidate image; not included in apps.json/Containerfile; not installed on any site. Inclusion requires candidate build review and lock/packaging acceptance. |
| F1 | F. Shared frontend shells | Eight application shells (including Contractor Portal), disabled manifests and deterministic builds | Statically validated | 8 apps + 4 services = 12 unique test hosts; all enabled flags false; build-apps emitted deterministic HTML and checksummed manifests. |
| F2 | F. Shared frontend shells | Local preview HTTP server runtime routes and API envelopes | Runtime-tested | foundation.test.mjs started the local Node HTTP preview server on 127.0.0.1 and verified health, applications, eight shell routes, 404/405 responses. |
| F3 | F. Shared frontend shells | Browser rendering, real authentication and enabled business UI flows | Blocked | All shells remain disabled with empty navigation/features; ADR-011 framework selection is proposed, not approved; no browser E2E was executed. |
| G1 | G. Cloudflare and storage | Private R2-compatible object storage interface with checksum, size and no-public-URL guarantees | Statically validated | storage.test.mjs passed: key traversal rejection, checksum/size validation, no-overwrite, explicit delete confirmation, no signed/public URL or credential surface. |
| G2 | G. Cloudflare and storage | D1 technical foundation SQL migration (platform tables and default-off feature flags) | Statically validated | 0001_platform_foundation.sql applied successfully to a disposable in-memory SQLite database; no business entities; feature_flags default 0. |
| G3 | G. Cloudflare and storage | Existing dedicated Cloudflare D1 and private R2 bindings | Externally validated | Existing repository evidence (2026-12-22) records provisioned dedicated D1, private documents R2 and separate private backup bucket with bindings verified externally; this run did not mutate or re-verify live Cloudflare resources. |
| G4 | G. Cloudflare and storage | Live Cloudflare/DNS/tunnel cutover and independent R2 document backup verification | Blocked | Live Cloudflare/DNS/tunnel mutation is prohibited; canonical domain discrepancy (proinspect.system vs proinspect.systems), hosting/provider selection and independent backup copy remain unresolved. |
| H1 | H. Security and recovery | No credentials committed; redaction, request correlation and diff hygiene | Statically validated | Targeted tracked-file secret marker scan clean; git diff --check passed; redaction/contract tests passed. |
| H2 | H. Security and recovery | Backup manifest, checksum verification and isolated restore tooling | Statically validated | runtime-scripts.test.mjs created/verified a synthetic backup manifest with Keycloak/Documenso dumps, detected tampering via restore-check.sh --local; restore-drill.sh restricts to disposable databases. |
| H3 | H. Security and recovery | Host capacity, live runtime backup and isolated PostgreSQL restore prerequisite | Blocked | Measured read-only: Docker linux, 4 CPUs, 3.83 GiB RAM (minimum 6 GiB); host filesystem 5.70 GiB free at 98% used (minimum 12 GiB). Below configured minimums; do not pull/build/run the combined stack or prune images. Existing local stack was not modified or used for backup; live backup and isolated restore rehearsal require an explicit operator window. |
| H4 | H. Security and recovery | Encrypted independent R2 restic backup, D1 export, document copy and recovery sign-off | Blocked | restic/rclone/private R2 credentials, D1 export token, independent destination approval and restore sign-off are external prerequisites not available in this session. |
| I1 | I. Acceptance and deployment | Candidate site install, migration, Flow health, backup and restore acceptance on ARM64 runner | Blocked | Requires accepted candidate image built by protected workflow and frappe_ci.py --apply on ubuntu-24.04-arm; not executed here. |
| I2 | I. Acceptance and deployment | Approved digest promotion to 16-dev and controlled existing-site cutover | Blocked | 16-dev promotion requires frappe-approved environment approval; site cutover requires maintenance authorization, recovery rehearsal and capacity. No deployment occurred. |
| J1 | J. Documentation and closeout | Mandatory closeout report and 24-step macOS-compatible deployment sequence | Statically validated | Closeout report present; deployment sequence contains 24 numbered steps. |

## Evidence boundary

- Executed locally: Node test suite, 8-shell build, Python lock/phase1/custom-app tests, pin and Compose static validation, shell syntax, ShellCheck, actionlint, SQLite migration parse, backup manifest tamper test, secret marker scan, git diff check.
- Not executed: remote ARM64 image build/publication, candidate site acceptance, Keycloak/Documenso runtime tests, live backup/restore rehearsal, Cloudflare/DNS/tunnel changes, deployment/cutover.
- External blockers remain regardless of local checks: GitHub protected environments, protected digest approval, hosting/capacity, canonical domain, live service credentials/certificates, independent backup destination and business source-of-truth approval.

