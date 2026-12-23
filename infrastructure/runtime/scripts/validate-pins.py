#!/usr/bin/env python3
"""Validate the runtime lock manifest, image pins and optional-profile config."""
from __future__ import annotations

import json
from pathlib import Path
import re
import sys

ROOT = Path(__file__).resolve().parents[1]
DIGEST = re.compile(r"^[^\s@]+@sha256:[a-f0-9]{64}$")
REQUIRED_ENV_PINS = {
    "MARIADB_IMAGE": "mariadb",
    "POSTGRES_IMAGE": "postgres",
    "REDIS_IMAGE": "redis",
    "MAILPIT_IMAGE": "mailpit",
    "CLOUDFLARED_IMAGE": "cloudflared",
    "KEYCLOAK_IMAGE": "keycloak",
    "DOCUMENSO_IMAGE": "documenso",
}


def fail(message: str) -> None:
    raise SystemExit(f"Pin validation failed: {message}")


def load_env_example() -> dict[str, str]:
    values: dict[str, str] = {}
    for line in (ROOT / ".env.example").read_text().splitlines():
        if not line or line.startswith("#") or "=" not in line:
            continue
        key, value = line.split("=", 1)
        if key in values:
            fail(f"duplicate .env.example key {key}")
        values[key] = value
    return values


def main() -> None:
    lock = json.loads((ROOT / "versions.lock.json").read_text())
    env = load_env_example()
    compose = (ROOT / "compose.yaml").read_text()
    tunnel_compose = (ROOT / "compose.tunnel.yaml").read_text()
    frappe_compose = (ROOT / "compose.frappe.yaml").read_text()

    # All supporting, identity and signing images must be immutable digest pins.
    for key, service in REQUIRED_ENV_PINS.items():
        value = env.get(key, "")
        if not DIGEST.fullmatch(value):
            fail(f"{key} in .env.example must be an immutable tag@sha256 digest")
        if service == "keycloak":
            expected = lock.get("keycloak", {}).get("image")
        elif service == "documenso":
            expected = lock.get("documenso", {}).get("image")
        elif service in ("mariadb", "redis"):
            expected = lock.get("frappe", {}).get(service)
        else:
            expected = lock.get(service)
        if expected != value:
            fail(f"{service} digest disagrees between .env.example and versions.lock.json")
        if f"${{{key}:?" not in compose + tunnel_compose:
            fail(f"compose files do not require {key} from the environment")

    for label, value in [
        ("frappe.mariadb", lock.get("frappe", {}).get("mariadb")),
        ("frappe.redis", lock.get("frappe", {}).get("redis")),
    ]:
        if not isinstance(value, str) or not DIGEST.fullmatch(value):
            fail(f"versions.lock.json {label} must be digest pinned")

    if re.search(r":latest\b", compose + tunnel_compose):
        fail("compose files must not use :latest")
    if re.search(r":(?:16-dev|sha-[0-9a-f]+)\b", frappe_compose):
        fail("compose.frappe.yaml must defer to an accepted FRAPPE_IMAGE digest")

    # Required local secret settings must remain placeholders, never values.
    for key in (
        "KEYCLOAK_ADMIN_PASSWORD",
        "MARIADB_ROOT_PASSWORD",
        "POSTGRES_PASSWORD",
        "KEYCLOAK_DB_PASSWORD",
        "DOCUMENSO_DB_PASSWORD",
        "DOCUMENSO_NEXTAUTH_SECRET",
        "DOCUMENSO_ENCRYPTION_KEY",
        "DOCUMENSO_ENCRYPTION_SECONDARY_KEY",
        "DOCUMENSO_SIGNING_PASSPHRASE",
        "DOCUMENSO_SMTP_PASSWORD",
        "DOCUMENSO_WEBHOOK_SECRET",
    ):
        if env.get(key) != "GENERATE_LOCALLY":
            fail(f"{key} must remain GENERATE_LOCALLY in .env.example")
    for key in ("MARIADB_ROOT_PASSWORD", "POSTGRES_PASSWORD", "KEYCLOAK_DB_PASSWORD", "DOCUMENSO_DB_PASSWORD"):
        if key not in compose and key not in (ROOT / "database" / "postgres-init.sh").read_text():
            fail(f"compose or database init does not consume {key}")

    # Profiles must remain opt-in and databases must never publish host ports.
    if re.search(r"^\s{2}(keycloak|documenso):\n(?:(?!profiles:).)*?^\s{2}\w", compose, re.S | re.M):
        # Simpler line-oriented check below is authoritative; this guards syntax drift.
        pass
    for service in ("mariadb", "postgres", "keycloak", "documenso", "redis-cache", "redis-queue"):
        match = re.search(rf"^  {re.escape(service)}:\n((?:    .*\n)+)", compose, re.M)
        if not match:
            fail(f"missing compose service {service}")
        block = match.group(1)
        if re.search(r"^\s+ports:", block, re.M):
            fail(f"{service} must not publish host ports")
    for service in ("keycloak", "documenso"):
        match = re.search(rf"^  {re.escape(service)}:\n((?:    .*\n)+)", compose, re.M)
        block = match.group(1) if match else ""
        if 'profiles: ["identity"]' not in block and 'profiles: ["signing"]' not in block:
            fail(f"{service} must stay behind an explicit opt-in profile")

    # Keycloak realm: public web client with S256 PKCE, no direct grants, no wildcards.
    realm = json.loads((ROOT / "keycloak" / "realm-proinspect.json").read_text())
    if realm.get("realm") != "proinspect" or realm.get("registrationAllowed") is not False:
        fail("realm must be proinspect with open registration disabled")
    clients = {c["clientId"]: c for c in realm.get("clients", [])}
    web = clients.get("proinspect-web")
    if not web or not web.get("publicClient") or web.get("directAccessGrantsEnabled"):
        fail("proinspect-web must be a public authorization-code client without direct grants")
    if not web.get("standardFlowEnabled") or not web.get("attributes", {}).get("pkce.code.challenge.method") == "S256":
        fail("proinspect-web must enforce S256 PKCE")
    for uri in web.get("redirectUris", []) + web.get("webOrigins", []):
        if "*" in uri or not uri.startswith("https://test"):
            fail(f"unexpected web client URI: {uri}")
    if len(web.get("redirectUris", [])) < 8:
        fail("web client must cover all eight test-prefixed application hosts")
    if any("secret" in c and c.get("clientId") != "proinspect-frappe" for c in clients.values()):
        fail("committed client secret detected in realm import")

    # Documenso certificate path points only to ignored local storage.
    if "/opt/documenso/keys/cert.p12" not in compose or "./.local/documenso-keys:/opt/documenso/keys:ro" not in compose:
        fail("Documenso must use the read-only local ignored certificate mount")
    if "NEXT_PUBLIC_UPLOAD_TRANSPORT: database" not in compose:
        fail("Documenso document storage transport must remain explicit")
    if "NEXT_PUBLIC_DISABLE_SIGNUP: \"true\"" not in compose:
        fail("Documenso public signup must be disabled")

    print("Runtime pins, profiles, realm and secret placeholders validated.")


if __name__ == "__main__":
    main()
