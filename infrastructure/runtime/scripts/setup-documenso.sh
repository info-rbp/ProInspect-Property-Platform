#!/usr/bin/env bash
# Starts the pinned Documenso signing profile and verifies its local health and
# signing certificate readiness. Requires explicit --apply.
# shellcheck source=common.sh
source "$(dirname -- "${BASH_SOURCE[0]}")/common.sh"
require_init
need curl
need python3

if (( $# != 1 )) || [[ "$1" != --apply ]]; then
  echo "Refusing to start signing profile without --apply." >&2
  exit 1
fi
test -r "$ROOT/.local/documenso-keys/cert.p12" || { echo "Missing local development signing certificate. Rerun bash scripts/init.sh with OpenSSL available." >&2; exit 1; }
services_compose up -d --pull never --wait --wait-timeout 300 postgres mailpit documenso
services_compose exec -T documenso node -e '
fetch("http://127.0.0.1:3000/api/health").then(async (r) => {
  if (!r.ok) process.exit(1);
  console.log(await r.text());
}).catch(() => process.exit(1));
'
status="$(services_compose exec -T documenso node -e '
fetch("http://127.0.0.1:3000/api/certificate-status").then(async (r) => {
  console.log(r.status);
}).catch(() => { process.exit(1); });
')"
[[ "$status" == 200 ]] || echo "Certificate status endpoint returned $status; inspect signing configuration before approving signing." >&2
cat <<'MSG'
Documenso profile is running with its dedicated PostgreSQL database and local
development signing certificate. Complete these private operator steps before
any signing lifecycle test:
1. Open the private test-sign origin through the tunnel or a temporary local
   port-forward and create the initial administrator (no shared/default admin).
2. Configure a webhook to the Frappe endpoint after ProInspect Connect is
   installed on the approved candidate site:
   https://test-frappe.proinspect.systems/api/method/proinspect_connect.api.webhooks.documenso
   Use the locally generated DOCUMENSO_WEBHOOK_SECRET from .env without printing
   it, and store the same value only in Frappe private site configuration.
3. Send only synthetic documents to synthetic recipients. Never use real
   identity documents or signing certificates.
MSG
