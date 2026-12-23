#!/usr/bin/env bash
# Non-destructive Documenso runtime checks. Does not send documents or email.
# Full signing lifecycle remains blocked until an administrator and API token
# are configured through the private UI; this script proves health, certificate
# readiness, unauthenticated rejection and webhook secret minimum strength.
# shellcheck source=common.sh
source "$(dirname -- "${BASH_SOURCE[0]}")/common.sh"
require_init
need python3

services_compose exec -T documenso node -e '
(async () => {
  const checks = await Promise.all([
    fetch("http://127.0.0.1:3000/api/health"),
    fetch("http://127.0.0.1:3000/api/certificate-status"),
    fetch("http://127.0.0.1:3000/api/v2/envelopes")
  ]);
  if (!checks[0].ok) throw new Error("Documenso health failed");
  if (checks[1].status !== 200) throw new Error("Signing certificate status unavailable");
  if (![401, 403].includes(checks[2].status)) throw new Error("Unauthenticated API was not rejected");
  const cert = await checks[1].json();
  if (String(JSON.stringify(cert)).toLowerCase().includes("not found")) throw new Error("Signing certificate not found");
  console.log("Documenso health, certificate readiness and unauthenticated API rejection passed.");
})().catch((error) => { console.error(error.message); process.exit(1); });
' 

python3 - "$ROOT/.env" <<'PY'
import sys
from pathlib import Path
values = {}
for line in Path(sys.argv[1]).read_text().splitlines():
    if "=" in line and not line.startswith("#"):
        key, value = line.split("=", 1)
        values[key] = value
secret = values.get("DOCUMENSO_WEBHOOK_SECRET", "")
if len(secret) < 24:
    raise SystemExit("DOCUMENSO_WEBHOOK_SECRET is missing or too short")
PY
echo "Documenso configuration checks passed. Full signing lifecycle remains a gated runtime test."
