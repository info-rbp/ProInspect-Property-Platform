#!/usr/bin/env bash
# shellcheck source=common.sh
source "$(dirname -- "${BASH_SOURCE[0]}")/common.sh"
require_init
grep -Eq '^TUNNEL_TOKEN=eyJ[^[:space:]]+$' .local/tunnel.env || { echo "Enter the tunnel token in .local/tunnel.env without printing it." >&2; exit 1; }
tunnel_compose up -d --pull never cloudflared
for _ in $(seq 1 30); do
  if curl -fsS --max-time 3 http://127.0.0.1:20241/ready >/dev/null 2>&1; then echo "Tunnel connector ready. Public hostname cutover is a separate step after origins are installed."; exit 0; fi
  sleep 2
done
echo "Connector not yet ready; inspect local cloudflared logs privately." >&2
exit 1
