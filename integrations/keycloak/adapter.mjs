import { createJsonAdapter } from "../index.mjs";

export function createKeycloakAdapter({
  baseUrl,
  realm = "proinspect",
  enabled = false,
  fetchImpl = globalThis.fetch,
  timeoutMs = 8_000
} = {}) {
  if (!/^[a-zA-Z0-9._-]+$/.test(realm)) throw new TypeError("Invalid Keycloak realm name");
  const prefix = `/realms/${encodeURIComponent(realm)}`;
  const adapter = createJsonAdapter({
    provider: "keycloak",
    baseUrl,
    enabled,
    fetchImpl,
    timeoutMs,
    allowHttpLoopback: true,
    getHeaders: async () => ({})
  });

  return Object.freeze({
    provider: "keycloak",
    realm,
    async discovery() {
      const response = await adapter.request(prefix + "/.well-known/openid-configuration");
      const value = response.data;
      if (!value || typeof value !== "object" || !value.issuer || !value.authorization_endpoint || !value.token_endpoint) {
        throw new Error("Invalid OIDC discovery document");
      }
      return value;
    },
    async userInfo(accessToken, signal) {
      if (typeof accessToken !== "string" || !accessToken) throw new TypeError("Access token required");
      const response = await adapter.request(prefix + "/protocol/openid-connect/userinfo", {
        headers: { authorization: "Bearer " + accessToken },
        signal
      });
      return response.data;
    }
  });
}

export function buildAuthorizationUrl({ authorizationEndpoint, clientId, redirectUri, scopes = ["openid"], state, nonce, codeChallenge, codeChallengeMethod = "S256" }) {
  if (!authorizationEndpoint || !clientId || !redirectUri || !state) {
    throw new TypeError("OIDC authorization URL requires endpoint, client, redirect and state");
  }
  if (codeChallenge && codeChallengeMethod !== "S256") throw new TypeError("Only S256 PKCE is supported");
  const url = new URL(authorizationEndpoint);
  url.searchParams.set("response_type", "code");
  url.searchParams.set("client_id", clientId);
  url.searchParams.set("redirect_uri", redirectUri);
  url.searchParams.set("scope", scopes.join(" "));
  url.searchParams.set("state", state);
  if (nonce) url.searchParams.set("nonce", nonce);
  if (codeChallenge) {
    url.searchParams.set("code_challenge", codeChallenge);
    url.searchParams.set("code_challenge_method", codeChallengeMethod);
  }
  return url.toString();
}
