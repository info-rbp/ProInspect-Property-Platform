#!/usr/bin/env python3
"""Static Compose validation using synthetic local values; never reads private .env."""
from __future__ import annotations

import os
from pathlib import Path
import secrets
import shutil
import subprocess
import sys
import tempfile

ROOT = Path(__file__).resolve().parents[1]


def synthetic_env() -> str:
    lines: list[str] = []
    for line in (ROOT / ".env.example").read_text().splitlines():
        if "=" in line and not line.startswith("#"):
            key, value = line.split("=", 1)
            if value == "GENERATE_LOCALLY":
                value = "synthetic_" + secrets.token_hex(24)
            lines.append(f"{key}={value}")
        else:
            lines.append(line)
    return "\n".join(lines) + "\n"


def main() -> None:
    if subprocess.run(["docker", "compose", "version"], capture_output=True).returncode != 0:
        print("docker compose CLI is unavailable", file=sys.stderr)
        sys.exit(2)
    env_text = synthetic_env()
    fd, path = tempfile.mkstemp(prefix="proinspect-compose-", suffix=".env")
    workdir = tempfile.mkdtemp(prefix="proinspect-compose-tunnel-")
    try:
        with os.fdopen(fd, "w") as handle:
            handle.write(env_text)
        os.chmod(path, 0o600)
        # Use a synthetic tunnel env file so CI and clean checkouts need no private .local state.
        tunnel_env = Path(workdir) / "tunnel.env"
        tunnel_env.write_text("TUNNEL_TOKEN=synthetic_" + secrets.token_hex(24) + "\n")
        os.chmod(tunnel_env, 0o600)
        tunnel_compose = Path(workdir) / "compose.tunnel.yaml"
        tunnel_compose.write_text(
            (ROOT / "compose.tunnel.yaml").read_text().replace("./.local/tunnel.env", str(tunnel_env))
        )
        for extra in (
            [],
            ["--profile", "identity"],
            ["--profile", "signing"],
            ["--profile", "identity", "--profile", "signing"],
        ):
            result = subprocess.run(
                [
                    "docker", "compose", "-p", "pi-config-check",
                    "--env-file", path,
                    "-f", str(ROOT / "compose.yaml"),
                    "-f", str(tunnel_compose),
                    *extra, "config", "--quiet",
                ],
                capture_output=True,
                text=True,
            )
            if result.returncode != 0:
                print(result.stderr.strip(), file=sys.stderr)
                raise SystemExit("Compose validation failed for " + (" ".join(extra) or "base profile"))
    finally:
        Path(path).unlink(missing_ok=True)
        shutil.rmtree(workdir, ignore_errors=True)
    print("Runtime, tunnel, identity and signing Compose profiles validate with synthetic environment.")


if __name__ == "__main__":
    main()
