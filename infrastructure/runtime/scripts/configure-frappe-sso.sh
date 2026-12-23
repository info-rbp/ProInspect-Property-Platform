#!/usr/bin/env bash
# Explicitly configure the native Frappe Keycloak Social Login Key on a site
# whose backend already contains an installed ProInspect Connect app. This
# mutates site authentication configuration and therefore requires --apply.
# shellcheck source=common.sh
source "$(dirname -- "${BASH_SOURCE[0]}")/common.sh"
require_init
need python3

apply=0
site=""
base_url="https://test-auth.proinspect.systems/realms/proinspect"
redirect_url="https://test-frappe.proinspect.systems/api/method/frappe.integrations.oauth2_logins.login_via_keycloak"
while [[ $# -gt 0 ]]; do
  case "$1" in
    --apply) apply=1 ;;
    --site) shift; site="${1:-}" ;;
    --base-url) shift; base_url="${1:-}" ;;
    --redirect-url) shift; redirect_url="${1:-}" ;;
    *) echo "Usage: bash scripts/configure-frappe-sso.sh --apply --site <site> [--base-url URL] [--redirect-url URL]" >&2; exit 2 ;;
  esac
  shift
done
if (( apply != 1 )) || [[ -z "$site" ]]; then
  echo "Refusing to change Frappe authentication without --apply and --site." >&2
  exit 1
fi
client_file="$ROOT/.local/keycloak-frappe-client.env"
test -r "$client_file" || { echo "Run bash scripts/setup-keycloak.sh --apply first." >&2; exit 1; }
test -f "$ROOT/.local/frappe.env" || { echo "Missing .local/frappe.env; candidate Frappe stack is not configured." >&2; exit 1; }

payload="$(python3 - "$client_file" "$base_url" "$redirect_url" <<'PY'
import json, sys
from pathlib import Path
values = {}
for line in Path(sys.argv[1]).read_text().splitlines():
    if "=" in line:
        key, value = line.split("=", 1)
        values[key] = value
secret = values.get("KEYCLOAK_FRAPPE_CLIENT_SECRET", "")
client_id = values.get("KEYCLOAK_FRAPPE_CLIENT_ID", "proinspect-frappe")
if len(secret) < 32:
    raise SystemExit("Missing local Frappe OIDC client secret")
print(json.dumps({
    "base_url": sys.argv[2],
    "client_id": client_id,
    "client_secret": secret,
    "redirect_url": sys.argv[3],
}))
PY
)"

# Send the secret only over stdin to the candidate backend. No shell history,
# application log or command argument contains it.
printf '%s' "$payload" | docker compose -p proinspect-frappe --env-file "$ROOT/.local/frappe.env" -f "$ROOT/compose.frappe.yaml" \
  exec -T backend env/bin/python -c '
import json
import sys
import frappe
site = sys.argv[1]
payload = json.load(sys.stdin)
frappe.init(site=site, sites_path="/home/frappe/frappe-bench/sites")
frappe.connect()
try:
    from proinspect_connect.setup.sso import configure
    print(json.dumps(configure(**payload)))
finally:
    frappe.destroy()
' "$site"
