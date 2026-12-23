# Documenso

Selected electronic signature service (ADR-006). Phase 1 provides **candidate configuration, webhook verification code and static/unit validation only**; no signing service is installed, started or configured on the existing environment.

## Candidate foundation

- Opt-in Compose profile `signing` (`documenso`) in [infrastructure/runtime/compose.yaml](../../infrastructure/runtime/compose.yaml), pinned to Documenso v2.23.1 digest; no host port published; signup/OIDC sign-in disabled; upload transport explicitly set to database.
- Dedicated PostgreSQL database/role `proinspect_documenso` via [postgres-init.sh](../../infrastructure/runtime/database/postgres-init.sh), with PUBLIC connect revoked.
- Local synthetic self-signed certificate generation into ignored `.local/documenso-keys/cert.p12` (mode 0600) by `init.sh` when OpenSSL is available; mounted read-only. Development only — not valid for real signing.
- Verified webhook adapters in `integrations/documenso/adapter.mjs` (v1 shared secret and v2 Standard Webhooks HMAC) and the `proinspect_connect` Frappe receiver included in candidate build inputs; unknown events ignored, no raw payload persistence. No candidate image has been built or published and no site has the receiver installed.
- Setup/test tooling: `setup-documenso.sh --apply` (certificate/health checks, private operator steps), `test-documenso-integration.sh` (health/certificate/unauth checks). Neither was executed in closeout; no document, email, admin, API token or webhook was created/configured.

Open blockers: runtime/signing lifecycle D3, licensing/API/webhook terms and legal execution requirements (ADR-013, ADR-014), production certificate, canonical domain/tunnel, candidate image build/site runtime acceptance for the `proinspect_connect` webhook endpoint, and host capacity. Keep credentials and signing keys external and private. See [Documenso integration guide](../../docs/integrations/DOCUMENSO.md), [licensing register](../../docs/registers/LICENSING_REGISTER.md) and [open blockers](../../docs/registers/OPEN_BLOCKERS_REGISTER.md).
