#!/usr/bin/env python3
"""Validate raw HTTP sections produced by test-keycloak-integration.sh."""
from __future__ import annotations

import base64
import json
import sys


def fail(message: str) -> None:
    raise SystemExit("Keycloak integration check failed: " + message)


def sections(raw: str) -> dict[str, str]:
    result: dict[str, str] = {}
    current = None
    lines: list[str] = []
    for line in raw.replace("\r\n", "\n").splitlines():
        if line.startswith("===") and line.endswith("==="):
            if current is not None:
                result[current] = "\n".join(lines)
            current = line[3:-3]
            lines = []
        elif current is not None:
            lines.append(line)
    if current is not None:
        result[current] = "\n".join(lines)
    return result


def parse_http(raw: str) -> tuple[int, str]:
    text = raw.replace("\r\n", "\n").strip("\n")
    header, separator, body = text.partition("\n\n")
    if not separator:
        fail("malformed HTTP response")
    status_line = header.splitlines()[0] if header else ""
    parts = status_line.split()
    if len(parts) < 2 or not parts[0].startswith("HTTP/"):
        fail("missing HTTP status line")
    try:
        status = int(parts[1])
    except ValueError:
        fail("non-numeric HTTP status")
    return status, body.strip()


def json_body(section: dict[str, str], name: str) -> dict:
    if name not in section:
        fail("missing response section " + name)
    _, body = parse_http(section[name])
    try:
        value = json.loads(body)
    except json.JSONDecodeError:
        fail(name + " response was not JSON")
    if not isinstance(value, dict):
        fail(name + " response was not a JSON object")
    return value


def status_of(section: dict[str, str], name: str) -> tuple[int, str]:
    if name not in section:
        fail("missing response section " + name)
    return parse_http(section[name])


def main() -> None:
    if len(sys.argv) != 2 or not sys.argv[1]:
        fail("expected synthetic username argument")
    username = sys.argv[1]
    parsed = sections(sys.stdin.read())

    status, body = status_of(parsed, "DISCOVERY")
    if status != 200:
        fail("OIDC discovery did not return 200")
    try:
        discovery = json.loads(body)
    except json.JSONDecodeError:
        fail("OIDC discovery was not JSON")
    if not isinstance(discovery, dict):
        fail("OIDC discovery was not an object")
    issuer = discovery.get("issuer")
    if not isinstance(issuer, str) or not issuer.endswith("/realms/proinspect"):
        fail("unexpected discovery issuer")
    for field in ("authorization_endpoint", "token_endpoint", "jwks_uri"):
        value = discovery.get(field)
        if not isinstance(value, str) or not value.startswith("http"):
            fail("discovery missing " + field)
    methods = discovery.get("code_challenge_methods_supported")
    if not isinstance(methods, list) or "S256" not in methods:
        fail("discovery does not advertise S256 PKCE")
    print("OIDC discovery checks passed.")

    status, _ = status_of(parsed, "ADMIN_UNAUTH")
    if status not in (401, 403):
        fail("unauthenticated admin API request was not rejected")
    print("Unauthenticated rejection check passed.")

    status, body = status_of(parsed, "TOKEN_BAD")
    if status not in (400, 401):
        fail("invalid synthetic credentials were not rejected")
    if "access_token" in body:
        fail("invalid synthetic credentials returned a token")
    print("Synthetic invalid-credential rejection check passed.")

    if "WEB_DIRECT_DENIED" not in parsed:
        fail("missing web client direct grant check")
    status, body = status_of(parsed, "WEB_DIRECT_DENIED")
    if status not in (400, 401, 403):
        fail("public web client unexpectedly allowed direct access grant")
    if "access_token" in body:
        fail("public web client returned a direct access token")

    status, body = status_of(parsed, "TOKEN_OK")
    if status != 200:
        fail("synthetic fixture token request failed")
    try:
        token_response = json.loads(body)
    except json.JSONDecodeError:
        fail("token response was not JSON")
    access_token = token_response.get("access_token") if isinstance(token_response, dict) else None
    if not isinstance(access_token, str) or access_token.count(".") != 2:
        fail("token response did not contain a JWT access token")
    try:
        padded = access_token.split(".")[1] + "==="
        claims = json.loads(base64.urlsafe_b64decode(padded))
    except Exception:
        fail("unable to decode synthetic access token claims")
    if claims.get("preferred_username") != username:
        fail("synthetic token subject mismatch")
    roles = (claims.get("realm_access") or {}).get("roles") or []
    if "platform-user" not in roles:
        fail("synthetic token is missing the technical realm role")
    token_issuer = claims.get("iss")
    if not isinstance(token_issuer, str) or not token_issuer.endswith("/realms/proinspect"):
        fail("synthetic token issuer mismatch")
    print("Synthetic token and realm role checks passed.")


if __name__ == "__main__":
    main()
