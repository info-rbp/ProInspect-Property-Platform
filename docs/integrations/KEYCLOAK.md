# Keycloak integration guide

Status: candidate configuration authored and statically validated (acceptance C1–C2); **runtime integration is blocked** (C3). Native Frappe SSO code is implemented but not applied to any site (C4). No Keycloak container was started, no realm/fixture/token was created and no live credential exists from this closeout.

## Selected architecture and candidate service

- Keycloak is the selected identity provider (ADR-005); application authorisation remains server-side.
- Compose profile `identity` in [infrastructure/runtime/compose.yaml](../../infrastructure/runtime/compose.yaml) defines service `keycloak` under project `proinspect-runtime`.
- Pin: `quay.io/keycloak/keycloak:26.8.4@sha256:2fb894a2f22d48cecaf538fa7c552e6cbd8958dbd4f39f5c2718fbdf37778b17` (pinned in `.env.example` and `versions.lock.json`; validated by `validate-pins.py`). Digest resolved from multi-platform manifest metadata; image not pulled/started.
- Dedicated PostgreSQL database `proinspect_keycloak` and role `proinspect_keycloak` (`LOGIN`, `NOSUPERUSER`, `NOCREATEDB`, `NOCREATEROLE`; PUBLIC `CONNECT` revoked) are created by `database/postgres-init.sh` on an empty PostgreSQL data volume. Live existing database roles were not mutated or re-verified.
- No host port is published. Container connects to `postgres` on the internal `identity` network and to `frappe` on `proinspect-runtime-frappe`; health check probes port 9000; memory limit `1g`; `restart: unless-stopped`.
- Realm import file mounted read-only: [infrastructure/runtime/keycloak/realm-proinspect.json](../../infrastructure/runtime/keycloak/realm-proinspect.json). Runtime command: `start --import-realm --http-enabled=true --hostname-strict=false --proxy-headers=xforwarded --health-enabled=true`. `KC_BOOTSTRAP_ADMIN_PASSWORD` comes from local `.env` (`GENERATE_LOCALLY` placeholder in example; `init.sh` generates locally).

## Realm and client design

- Realm `proinspect`; registration disabled; login with email allowed; duplicate emails disallowed; username editing/reset password/remember me/verify email disabled; `sslRequired: external`.
- Brute-force protection enabled with bounded waits; password policy `length(12) and notUsername`; access token lifespan 300s; idle/max sessions bounded; refresh token rotation with reuse 0; events/admin events disabled.
- One technical realm role `platform-user` for authenticated development shells; it grants **no application authorisation**.
- Committed public client `proinspect-web`: OIDC public client, standard authorization-code flow only, implicit/direct grants/service accounts disabled, S256 PKCE required, redirect URIs and web origins limited to the eight `https://test-*.proinspect.systems/auth/callback` application hosts; front-channel logout enabled and post-logout URIs limited to those test hosts. No client secret is committed.
- Confidential Frappe client `proinspect-frappe` is **not** committed; `setup-keycloak.sh --apply` creates/updates it locally with a generated secret stored only in ignored `.local/keycloak-frappe-client.env` (mode `0600`). It is non-public, standard flow only, no direct grants/service accounts, S256 PKCE, allowed redirects `https://test-frappe.proinspect.systems/api/method/frappe.integrations.oauth2_logins.login_via_keycloak` and local `http://127.0.0.1:8081/...`, post-logout `https://test-frappe.proinspect.systems/*`.
- Isolated test client `proinspect-test` is created only with `--with-test-fixtures`: public OIDC client with direct grant enabled solely to obtain synthetic test tokens; no redirects/origins; marked not for applications.

## Local setup and runtime checks (not executed in closeout)

Requires capacity/pass, authorization, initialized `.env` (`bash scripts/init.sh`), and pinned images pulled (`bash scripts/pull-images.sh`). Commands are Bash from `infrastructure/runtime`:

```bash
bash -c '
  set -euo pipefail
  cd infrastructure/runtime
  bash scripts/setup-keycloak.sh --apply --with-test-fixtures
  bash scripts/test-keycloak-integration.sh
'
```

`setup-keycloak.sh --apply` starts `keycloak` with `--pull never`, waits for admin API and imported realm, configures the confidential `proinspect-frappe` client, and with `--with-test-fixtures` creates  `synthetic-test-user` with a random password in `.local/keycloak-test-user.env` (emailVerified, enabled, `platform-user`), sets its password via `kcadm set-password`, and creates/updates `proinspect-test`. Secrets are never printed.

`test-keycloak-integration.sh` requires `.local/keycloak-test-user.env` and performs raw HTTP checks from inside the container (`/dev/tcp` to loopback:8080), validated by `scripts/verify-keycloak-integration.py`:

1. `GET /realms/proinspect/.well-known/openid-configuration` → 200 JSON; issuer ends `/realms/proinspect`; authorization/token/jwks endpoints present; S256 PKCE advertised.
2. Unauthenticated `GET /admin/realms/proinspect/users` → 401/403.
3. Invalid password token request → 400/401 and no access token.
4. `proinspect-web` direct-grant request denied (400/401/403, no token).
5. `proinspect-test` password grant with synthetic fixture → 200 JWT; claims `preferred_username` matches fixture, `realm_access.roles` includes `platform-user`, issuer ends `/realms/proinspect`.
6. Realm client least-privilege configuration checks for `proinspect-web` and `proinspect-frappe` (public/confidential, flows, PKCE S256).

Output never includes tokens or passwords. **Observed runtime results: none — blocked by C3/OB-04.**

## Native Frappe SSO configuration (not applied)

`scripts/configure-frappe-sso.sh --apply --site <site>` requires `.local/keycloak-frappe-client.env`, `.local/frappe.env` and a candidate backend where `proinspect_connect` is already installed. It reads the client secret locally and sends JSON over stdin (not command arguments) to backend Python, which calls `proinspect_connect.setup.sso.configure()`:

- builds native Frappe `Social Login Key` for provider `Keycloak` with `custom_base_url=1`, HTTPS-validated `base_url` (default `https://test-auth.proinspect.systems/realms/proinspect`), `client_id`, `client_secret`, redirect URL, standard OIDC protocol paths, `user_id_property=preferred_username`, authorization request code/`openid`, and **`sign_ups = Deny`**;
- creates or updates the single Keycloak provider record on the site, committing the change.
- Default service hostname remains a placeholder until runtime/tunnel cutover; canonical domain discrepancy is unresolved. `proinspect_connect` is included in candidate build inputs but no candidate image has been built/published and no site has it installed (OB-06); apply SSO only to an approved candidate site in an authorized maintenance window.

## Security and operational notes

- Keep realm exports/credential-bearing exports private; runtime realm export in `backup.sh` uses `--users skip` because credentials remain in PostgreSQL dump.
- Do not enable public registration or create real users/fixtures in this phase. Do not expose Keycloak/PostgreSQL host ports.
- Proxy headers/hostname strict false are development settings behind the tunnel; production hostname/HTTPS settings require review.
- Test scripts are non-destructive to existing site/database except the local Keycloak profile/database fixtures they create. Stop at any failed check and preserve private diagnostics.

See [realm file](../../infrastructure/runtime/keycloak/realm-proinspect.json), [setup-keycloak.sh](../../infrastructure/runtime/scripts/setup-keycloak.sh), [test-keycloak-integration.sh](../../infrastructure/runtime/scripts/test-keycloak-integration.sh), [verify-keycloak-integration.py](../../infrastructure/runtime/scripts/verify-keycloak-integration.py), [services/keycloak/README.md](../../services/keycloak/README.md).
