#!/usr/bin/env bash
# shellcheck source=common.sh
source "$(dirname -- "${BASH_SOURCE[0]}")/common.sh"
need python3
need docker
docker info >/dev/null
docker compose version
python3 - <<'PY'
from pathlib import Path
import os
import secrets
import shutil
import subprocess

local = Path(".local")
local.mkdir(mode=0o700, exist_ok=True)
os.chmod(local, 0o700)
for name in ("backups", "logs", "restore", "documenso-keys"):
    p = local / name
    p.mkdir(mode=0o700, exist_ok=True)
    os.chmod(p, 0o700)

def create_new(path, text, mode=0o600):
    try:
        fd = os.open(path, os.O_WRONLY | os.O_CREAT | os.O_EXCL, mode)
    except FileExistsError:
        print(f"Preserved {path}")
        return False
    with os.fdopen(fd, "w") as f:
        f.write(text)
    print(f"Created {path}")
    return True

def generated(line):
    return line.replace("GENERATE_LOCALLY", secrets.token_hex(32)) if "GENERATE_LOCALLY" in line and not line.startswith("#") else line

example_lines = Path(".env.example").read_text().splitlines()
env_path = Path(".env")
if not env_path.exists():
    create_new(env_path, "\n".join(generated(line) for line in example_lines) + "\n")
else:
    current = env_path.read_text().splitlines()
    existing = {line.split("=", 1)[0] for line in current if "=" in line and not line.startswith("#")}
    additions = []
    for line in example_lines:
        if "=" in line and not line.startswith("#"):
            key = line.split("=", 1)[0]
            if key not in existing:
                additions.append(generated(line))
    if additions:
        env_path.write_text("\n".join(current + ["# Added by init.sh without changing existing values"] + additions) + "\n")
        os.chmod(env_path, 0o600)
        print("Added missing non-secret settings and generated local credentials in .env")
    else:
        print("Preserved .env")

create_new(local / "tunnel.env", "TUNNEL_TOKEN=\n")
create_new(local / "backup.env", "# Private trusted shell configuration; set values locally, never commit.\n" + Path("backups/backup.env.example").read_text())
create_new(local / "app-backup-paths.txt", "# Absolute paths to approved native application backup outputs, one per line.\n")

env_values = {}
for line in env_path.read_text().splitlines():
    if "=" in line and not line.startswith("#"):
        key, value = line.split("=", 1)
        env_values[key] = value

keys = local / "documenso-keys"
cert = keys / "cert.p12"
if cert.exists():
    os.chmod(cert, 0o600)
    print(f"Preserved {cert}")
elif shutil.which("openssl") is None:
    print("openssl not found: Documenso development signing certificate was not generated; signing stays unavailable until an operator creates one.", file=os.sys.stderr)
else:
    passphrase = env_values.get("DOCUMENSO_SIGNING_PASSPHRASE", "")
    if len(passphrase) < 32:
        raise SystemExit("Refusing to generate signing certificate without a generated DOCUMENSO_SIGNING_PASSPHRASE")
    key_tmp = keys / "signing-key.pem"
    crt_tmp = keys / "signing-cert.pem"
    env = os.environ.copy()
    env["PROINSPECT_SIGNING_PASSPHRASE"] = passphrase
    try:
        subprocess.run([
            "openssl", "req", "-x509", "-newkey", "rsa:2048", "-nodes",
            "-keyout", str(key_tmp), "-out", str(crt_tmp), "-days", "365",
            "-subj", "/CN=ProInspect Development Signing (SYNTHETIC TEST ONLY)"
        ], check=True, env=env, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        subprocess.run([
            "openssl", "pkcs12", "-export", "-out", str(cert),
            "-inkey", str(key_tmp), "-in", str(crt_tmp),
            "-passout", "env:PROINSPECT_SIGNING_PASSPHRASE", "-name", "proinspect-development-signing"
        ], check=True, env=env, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        os.chmod(cert, 0o600)
        os.chmod(crt_tmp, 0o644)
        print(f"Created {cert} (self-signed synthetic local development certificate; replace before any real signing)")
    except subprocess.CalledProcessError:
        cert.unlink(missing_ok=True)
        print("Unable to generate the local Documenso signing certificate with this OpenSSL version; signing stays unavailable.", file=os.sys.stderr)
    finally:
        key_tmp.unlink(missing_ok=True)
PY
python3 "$ROOT/scripts/validate-pins.py"
compose config --quiet
all_compose config --quiet
printf 'Runtime configuration valid. Review pinned image references, then run bash scripts/pull-images.sh and bash scripts/start.sh.\n'
