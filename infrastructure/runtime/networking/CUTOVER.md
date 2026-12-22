# Tunnel and hostname cutover
Tunnel proinspect-property-platform-runtime already exists with the ingress in tunnel-ingress.json. Do not create another tunnel. Retrieve its connector token from Cloudflare Zero Trust > Networks > Tunnels, save it as TUNNEL_TOKEN=... in ignored .local/tunnel.env, then run bash scripts/start-tunnel.sh. Never send the token through chat or GitHub.

Once the connector is healthy and each service is installed, attach the upstream app to the corresponding named Docker network and give the specified service alias:
- Frappe frontend: proinspect-runtime-frappe, alias frappe-frontend, port 8080
- Keycloak: proinspect-runtime-identity, alias keycloak, port 8080
- Documenso: proinspect-runtime-signing, alias documenso, port 3000

These hostnames still belong to the central Worker until cutover. For each ready origin: verify internal HTTP and required proxy/hostname settings, apply the required access policy, remove only that exact hostname from the Worker's declared domains (keep it in service registry), let CI deploy the updated domain config, verify the Worker custom domain released, then create the proxied CNAME to the existing tunnel UUID.cfargotunnel.com. Check external HTTPS, auth/session security and origin functionality. Do not replace any existing non-test DNS record. Roll back by removing the new tunnel DNS record and restoring the Worker placeholder domain in source control. Keep database ports and Docker socket unpublished. Until this step, no origin is publicly routed.
