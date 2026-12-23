#!/usr/bin/env python3
"""Static Compose validation using synthetic local values; never reads private .env."""
from __future__ import annotations

import os
from pathlib import Path
import secrets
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
    try:
        with os.fdopen(fd, "w") as handle:
            handle.write(env_text)
        os.chmod(path, 0o600)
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
                    "-f", str(ROOT / "compose.tunnel.yaml"),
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
    print("Runtime, tunnel, identity and signing Compose profiles validate with synthetic environment.")


if __name__ == "__main__":
    main()
