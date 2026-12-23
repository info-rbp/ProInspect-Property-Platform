#!/usr/bin/env bash
# Create or update the development-only confidential Frappe OIDC client and,
# optionally, a synthetic integration-test user/client. Never prints secrets.
# Requires the identity profile running and explicit --apply.
# shellcheck source=common.sh
source "$(dirname -- "${BASH_SOURCE[0]}")/common.sh"
require_init
need python3
need curl

apply=0
with_fixtures=0
for arg in "$@"; do
  case "$arg" in
    --apply) apply=1 ;;
    --with-test-fixtures) with_fixtures=1 ;;
    *) echo "Usage: bash scripts/setup-keycloak.sh --apply [--with-test-fixtures]" >&2; exit 2 ;;
  esac
done
(( apply == 1 )) || { echo "Refusing to change identity configuration without --apply." >&2; exit 1; }

services_compose up -d --pull never --wait --wait-timeout 240 keycloak

ready=0
for _ in $(seq 1 45); do
  # single quotes are intentional: the inner script expands inside the container.
  # shellcheck disable=SC2016
  if services_compose exec -T keycloak bash -ec '
    KCADM=/opt/keycloak/bin/kcadm.sh
    "$KCADM" config credentials --server http://127.0.0.1:8080 --realm master \
      --user "${KC_BOOTSTRAP_ADMIN_USERNAME:-admin}" --password "$KC_BOOTSTRAP_ADMIN_PASSWORD" >/dev/null 2>&1 &&
    "$KCADM" get realms/proinspect --fields realm >/dev/null 2>&1
  ' >/dev/null 2>&1; then
    ready=1
    break
  fi
  sleep 2
done
(( ready == 1 )) || { echo "Keycloak admin API and imported realm did not become ready." >&2; exit 1; }

client_secret_file="$ROOT/.local/keycloak-frappe-client.env"
if [[ -f "$client_secret_file" ]]; then
  client_secret="$(python3 - "$client_secret_file" <<'PY'
import sys
from pathlib import Path
for line in Path(sys.argv[1]).read_text().splitlines():
    if line.startswith("KEYCLOAK_FRAPPE_CLIENT_SECRET="):
        print(line.split("=", 1)[1])
        break
PY
)"
else
  client_secret="$(python3 -c 'import secrets; print(secrets.token_urlsafe(48))')"
  umask 077
  printf 'KEYCLOAK_FRAPPE_CLIENT_ID=proinspect-frappe\nKEYCLOAK_FRAPPE_CLIENT_SECRET=%s\n' "$client_secret" > "$client_secret_file"
  chmod 600 "$client_secret_file"
fi
[[ ${#client_secret} -ge 32 ]] || { echo "Existing local client secret is invalid." >&2; exit 1; }

client_json="$(python3 - "$client_secret" <<'PY'
import json, sys
secret = sys.argv[1]
print(json.dumps({
  "clientId": "proinspect-frappe",
  "name": "ProInspect Frappe (development)",
  "enabled": True,
  "protocol": "openid-connect",
  "publicClient": False,
  "standardFlowEnabled": True,
  "implicitFlowEnabled": False,
  "directAccessGrantsEnabled": False,
  "serviceAccountsEnabled": False,
  "clientAuthenticatorType": "client-secret",
  "secret": secret,
  "redirectUris": [
    "https://test-frappe.proinspect.systems/api/method/frappe.integrations.oauth2_logins.login_via_keycloak",
    "http://127.0.0.1:8081/api/method/frappe.integrations.oauth2_logins.login_via_keycloak"
  ],
  "webOrigins": [
    "https://test-frappe.proinspect.systems",
    "http://127.0.0.1:8081"
  ],
  "attributes": {
    "pkce.code.challenge.method": "S256",
    "post.logout.redirect.uris": "https://test-frappe.proinspect.systems/*"
  }
}))
PY
)"

# single quotes are intentional: the inner script expands inside the container.
# shellcheck disable=SC2016
printf '%s' "$client_json" | services_compose exec -T keycloak bash -ec '
set -euo pipefail
KCADM=/opt/keycloak/bin/kcadm.sh
"$KCADM" config credentials --server http://127.0.0.1:8080 --realm master \
  --user "${KC_BOOTSTRAP_ADMIN_USERNAME:-admin}" --password "$KC_BOOTSTRAP_ADMIN_PASSWORD" >/dev/null
payload="$(cat)"
client_id="$("$KCADM" get clients -r proinspect -q clientId=proinspect-frappe --fields id --format csv --noquotes 2>/dev/null | tail -n 1 | tr -d "\r\" ")"
if [[ -n "$client_id" ]]; then
  printf "%s" "$payload" | "$KCADM" update "clients/$client_id" -r proinspect -f - >/dev/null
  echo "Updated proinspect-frappe client"
else
  printf "%s" "$payload" | "$KCADM" create clients -r proinspect -f - >/dev/null
  echo "Created proinspect-frappe client"
fi
'

echo "Frappe client configured. Secret is stored only in ignored .local/keycloak-frappe-client.env."

if (( with_fixtures == 1 )); then
  fixture_password="$(python3 -c 'import secrets; print(secrets.token_urlsafe(32))')"
  fixture_file="$ROOT/.local/keycloak-test-user.env"
  umask 077
  printf 'KEYCLOAK_TEST_USERNAME=synthetic-test-user\nKEYCLOAK_TEST_PASSWORD=%s\nKEYCLOAK_TEST_EMAIL=synthetic-test-user@test.proinspect.systems\n' "$fixture_password" > "$fixture_file"
  chmod 600 "$fixture_file"
  test_json="$(python3 - <<'PY'
import json
print(json.dumps({
  "clientId": "proinspect-test",
  "name": "ProInspect isolated development token test (not for applications)",
  "enabled": True,
  "protocol": "openid-connect",
  "publicClient": True,
  "standardFlowEnabled": False,
  "implicitFlowEnabled": False,
  "directAccessGrantsEnabled": True,
  "serviceAccountsEnabled": False,
  "redirectUris": [],
  "webOrigins": [],
  "attributes": {"pkce.code.challenge.method": "S256"}
}))
PY
)"
  # single quotes are intentional: the inner script expands inside the container.
  # shellcheck disable=SC2016
  printf '%s\n%s\n' "$fixture_password" "$test_json" | services_compose exec -T keycloak bash -ec '
set -euo pipefail
IFS= read -r fixture_password
payload="$(cat)"
KCADM=/opt/keycloak/bin/kcadm.sh
"$KCADM" config credentials --server http://127.0.0.1:8080 --realm master \
  --user "${KC_BOOTSTRAP_ADMIN_USERNAME:-admin}" --password "$KC_BOOTSTRAP_ADMIN_PASSWORD" >/dev/null
client_id="$("$KCADM" get clients -r proinspect -q clientId=proinspect-test --fields id --format csv --noquotes 2>/dev/null | tail -n 1 | tr -d "\r\" ")"
if [[ -n "$client_id" ]]; then
  printf "%s" "$payload" | "$KCADM" update "clients/$client_id" -r proinspect -f - >/dev/null
else
  printf "%s" "$payload" | "$KCADM" create clients -r proinspect -f - >/dev/null
fi
user_id="$("$KCADM" get users -r proinspect -q username=synthetic-test-user --fields id --format csv --noquotes 2>/dev/null | grep -E "^[a-f0-9-]{36}$" | tail -n 1 | tr -d "\r")"
if [[ -z "$user_id" ]]; then
  "$KCADM" create users -r proinspect \
    -s username=synthetic-test-user -s enabled=true -s emailVerified=true \
    -s email=synthetic-test-user@test.proinspect.systems \
    -s firstName=Synthetic -s lastName=Tester >/dev/null
  user_id="$("$KCADM" get users -r proinspect -q username=synthetic-test-user --fields id --format csv --noquotes 2>/dev/null | grep -E "^[a-f0-9-]{36}$" | tail -n 1 | tr -d "\r")"
fi
[[ -n "$user_id" ]] || { echo "Unable to resolve synthetic user id" >&2; exit 1; }
"$KCADM" set-password -r proinspect --userid "$user_id" --new-password "$fixture_password" >/dev/null
"$KCADM" update "users/$user_id" -r proinspect -s emailVerified=true -s enabled=true >/dev/null
"$KCADM" add-roles -r proinspect --uusername synthetic-test-user --rolename platform-user >/dev/null
echo "Synthetic integration-test fixture and client configured."
'
  echo "Synthetic fixture credentials stored only in ignored .local/keycloak-test-user.env."
fi
