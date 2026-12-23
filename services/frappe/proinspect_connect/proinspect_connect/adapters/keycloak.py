"""Keycloak OIDC technical adapter. Disabled by default."""
from __future__ import annotations

from typing import Any
from urllib.parse import parse_qsl, urlencode, urlsplit, urlunsplit

from .base import JsonAdapter


def validate_discovery(document: Any) -> dict[str, Any]:
    if not isinstance(document, dict):
        raise ValueError("OIDC discovery must be an object")
    for key in ("issuer", "authorization_endpoint", "token_endpoint", "jwks_uri"):
        if not isinstance(document.get(key), str) or not document[key].startswith("https://"):
            raise ValueError(f"OIDC discovery field missing or insecure: {key}")
    return document


def build_authorization_url(
    *,
    authorization_endpoint: str,
    client_id: str,
    redirect_uri: str,
    state: str,
    nonce: str | None = None,
    code_challenge: str | None = None,
    code_challenge_method: str = "S256",
    scopes: tuple[str, ...] = ("openid",),
) -> str:
    if not authorization_endpoint.startswith("https://"):
        raise ValueError("Authorization endpoint must use HTTPS")
    if not client_id or not redirect_uri or not state:
        raise ValueError("client_id, redirect_uri and state are required")
    if code_challenge and code_challenge_method != "S256":
        raise ValueError("Only S256 PKCE is supported")
    query = [
        ("response_type", "code"),
        ("client_id", client_id),
        ("redirect_uri", redirect_uri),
        ("scope", " ".join(scopes)),
        ("state", state),
    ]
    if nonce:
        query.append(("nonce", nonce))
    if code_challenge:
        query.extend([("code_challenge", code_challenge),
                      ("code_challenge_method", code_challenge_method)])
    parts = urlsplit(authorization_endpoint)
    existing = list(parse_qsl(parts.query, keep_blank_values=True))
    return urlunsplit((parts.scheme, parts.netloc, parts.path, urlencode(existing + query), ""))


class KeycloakAdapter(JsonAdapter):
    def __init__(self, *, base_url: str, realm: str = "proinspect", enabled: bool = False,
                 allow_http_loopback: bool = False, **kwargs: Any):
        if not realm or any(ch not in "abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789._-" for ch in realm):
            raise ValueError("Invalid Keycloak realm name")
        self.realm = realm
        super().__init__(
            provider="keycloak", base_url=base_url, enabled=enabled,
            allow_http_loopback=allow_http_loopback, **kwargs,
        )

    def discovery(self) -> dict[str, Any]:
        response = self.request(f"/realms/{self.realm}/.well-known/openid-configuration")
        return validate_discovery(response.data)

    def userinfo(self, access_token: str) -> dict[str, Any]:
        if not access_token:
            raise ValueError("Access token required")
        response = self.request(
            f"/realms/{self.realm}/protocol/openid-connect/userinfo",
            headers={"authorization": f"Bearer {access_token}"},
        )
        if not isinstance(response.data, dict):
            raise ValueError("Invalid userinfo response")
        return response.data
