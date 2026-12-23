#!/usr/bin/env bash
# Non-destructive local Keycloak integration checks. Requires the identity
# profile running and setup-keycloak.sh --apply --with-test-fixtures executed.
# Performs OIDC discovery, unauthenticated rejection, synthetic token issuance
# and least-privilege client checks. Never prints credentials or tokens.
# shellcheck source=common.sh
source "$(dirname -- "${BASH_SOURCE[0]}")/common.sh"
require_init
need curl
need python3

fixture="$ROOT/.local/keycloak-test-user.env"
test -r "$fixture" || { echo "Synthetic fixture missing; run bash scripts/setup-keycloak.sh --apply --with-test-fixtures first." >&2; exit 1; }

fixture_values="$(python3 - "$fixture" <<'PY'
import sys
from pathlib import Path
values = {}
for line in Path(sys.argv[1]).read_text().splitlines():
    if "=" in line:
        key, value = line.split("=", 1)
        values[key] = value
for key in ("KEYCLOAK_TEST_USERNAME", "KEYCLOAK_TEST_PASSWORD"):
    value = values.get(key, "")
    if not value:
        raise SystemExit("Missing " + key)
    print(value)
PY
)"
username="$(printf '%s\n' "$fixture_values" | sed -n '1p')"
password="$(printf '%s\n' "$fixture_values" | sed -n '2p')"
[[ "$username" =~ ^[A-Za-z0-9._-]+$ && "$password" =~ ^[A-Za-z0-9._~-]+$ ]] || { echo "Fixture contains unsupported characters." >&2; exit 1; }

# single quotes are intentional: the inner script expands inside the container.
# shellcheck disable=SC2016
client_json="$(services_compose exec -T keycloak bash -ec '
  set -euo pipefail
  KCADM=/opt/keycloak/bin/kcadm.sh
  "$KCADM" config credentials --server http://127.0.0.1:8080 --realm master \
    --user "${KC_BOOTSTRAP_ADMIN_USERNAME:-admin}" --password "$KC_BOOTSTRAP_ADMIN_PASSWORD" >/dev/null
  for client in proinspect-web proinspect-frappe; do
    id="$("$KCADM" get clients -r proinspect -q clientId="$client" --fields id --format csv --noquotes | tail -n 1 | tr -d "\r\" ")"
    test -n "$id"
    "$KCADM" get "clients/$id" -r proinspect --fields clientId,publicClient,standardFlowEnabled,directAccessGrantsEnabled,attributes --format json
  done
')"
python3 -c '
import json, sys
clients = {}
decoder = json.JSONDecoder()
raw = sys.stdin.read().strip()
pos = 0
while pos < len(raw):
    while pos < len(raw) and raw[pos].isspace():
        pos += 1
    if pos >= len(raw):
        break
    value, end = decoder.raw_decode(raw, pos)
    for item in (value if isinstance(value, list) else [value]):
        if isinstance(item, dict) and item.get("clientId"):
            clients[item["clientId"]] = item
    pos = end
web = clients.get("proinspect-web", {})
frappe = clients.get("proinspect-frappe", {})
if not web.get("publicClient") or not web.get("standardFlowEnabled") or web.get("directAccessGrantsEnabled"):
    raise SystemExit("proinspect-web client settings are not least privilege")
if frappe.get("publicClient") or not frappe.get("standardFlowEnabled") or frappe.get("directAccessGrantsEnabled"):
    raise SystemExit("proinspect-frappe client settings are not least privilege")
if frappe.get("attributes", {}).get("pkce.code.challenge.method") != "S256":
    raise SystemExit("proinspect-frappe must require S256 PKCE")
if web.get("attributes", {}).get("pkce.code.challenge.method") != "S256":
    raise SystemExit("proinspect-web must require S256 PKCE")
print("Realm client least-privilege checks passed.")
' <<< "$client_json"

# single quotes are intentional: the inner script expands inside the container.
# shellcheck disable=SC2016
container_output="$(printf '%s\n%s\n' "$username" "$password" | services_compose exec -T keycloak bash -ec '
set -euo pipefail
IFS= read -r username
IFS= read -r password
request() {
  local method="$1" path="$2" body="${3:-}"
  exec 3<>/dev/tcp/127.0.0.1/8080
  if [[ -n "$body" ]]; then
    printf "%s %s HTTP/1.0\r\nHost: localhost\r\nContent-Type: application/x-www-form-urlencoded\r\nContent-Length: %s\r\nConnection: close\r\n\r\n%s" \
      "$method" "$path" "${#body}" "$body" >&3
  else
    printf "%s %s HTTP/1.0\r\nHost: localhost\r\nConnection: close\r\n\r\n" "$method" "$path" >&3
  fi
  cat <&3
  exec 3>&-
}
printf "===DISCOVERY===\n"
request GET /realms/proinspect/.well-known/openid-configuration
printf "\n===ADMIN_UNAUTH===\n"
request GET /admin/realms/proinspect/users
printf "\n===TOKEN_BAD===\n"
request POST /realms/proinspect/protocol/openid-connect/token "grant_type=password&client_id=proinspect-test&username=${username}&password=invalid-${password}"
printf "\n===WEB_DIRECT_DENIED===\n"
request POST /realms/proinspect/protocol/openid-connect/token "grant_type=password&client_id=proinspect-web&username=${username}&password=${password}"
printf "\n===TOKEN_OK===\n"
request POST /realms/proinspect/protocol/openid-connect/token "grant_type=password&client_id=proinspect-test&username=${username}&password=${password}"
printf "\n===END===\n"
')"

python3 "$ROOT/scripts/verify-keycloak-integration.py" "$username" <<< "$container_output"
echo "Keycloak integration checks passed."
