# Keycloak

Selected central identity provider (ADR-005). Phase 1 provides **candidate configuration and static/unit validation only**; no identity service is installed, started or configured on the existing environment.

## Candidate foundation

- Opt-in Compose profile `identity` (`keycloak`) in [infrastructure/runtime/compose.yaml](../../infrastructure/runtime/compose.yaml), pinned to Keycloak 26.8.4 digest; no host port published.
- Dedicated PostgreSQL database/role `proinspect_keycloak` created by [postgres-init.sh](../../infrastructure/runtime/database/postgres-init.sh) on an empty data volume; PUBLIC connect revoked.
- Hardened realm import [realm-proinspect.json](../../infrastructure/runtime/keycloak/realm-proinspect.json): registration/username editing/reset disabled, brute-force protection, public PKCE S256 authorization-code web client, no committed secrets.
- Setup/test tooling: `setup-keycloak.sh` (creates confidential Frappe client and optional synthetic-only test client/user in ignored `.local/`), `test-keycloak-integration.sh` + `verify-keycloak-integration.py` (non-destructive discovery/token/least-privilege checks), `configure-frappe-sso.sh` (native Frappe Social Login Key over stdin; not applied).
- Runtime acceptance C3 is **blocked**: identity profile was not started in the 2026-12-23 closeout, and no runtime credentials, fixtures or tokens were created.

Do not create real users, enable public registration, commit credential-bearing exports or expose ports. Keep realm exports private. See [Keycloak integration guide](../../docs/integrations/KEYCLOAK.md), [security and secrets](../../docs/operations/SECURITY_AND_SECRETS.md) and [open blockers](../../docs/registers/OPEN_BLOCKERS_REGISTER.md).
