#!/usr/bin/env bash
source "$(dirname -- "${BASH_SOURCE[0]}")/common.sh"
need python3
need docker
docker info >/dev/null
docker compose version
python3 - <<'PY'
from pathlib import Path
import os, secrets
local = Path(".local")
local.mkdir(mode=0o700, exist_ok=True)
os.chmod(local, 0o700)
for name in ("backups", "logs", "restore"):
    p = local / name
    p.mkdir(mode=0o700, exist_ok=True)
    os.chmod(p, 0o700)
def create(path, text):
    try:
        fd = os.open(path, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600)
    except FileExistsError:
        print(f"Preserved {path}")
        return
    with os.fdopen(fd, "w") as f:
        f.write(text)
    print(f"Created {path}")
lines = Path(".env.example").read_text().splitlines()
create(".env", "\n".join(line.replace("GENERATE_LOCALLY", secrets.token_hex(32)) if "GENERATE_LOCALLY" in line and not line.startswith("#") else line for line in lines) + "\n")
create(".local/tunnel.env", "TUNNEL_TOKEN=\n")
create(".local/backup.env", "# Private trusted shell configuration; set values locally, never commit.\n" + Path("backups/backup.env.example").read_text())
create(".local/app-backup-paths.txt", "# Absolute paths to approved native application backup outputs, one per line.\n")
PY
compose config --quiet
printf 'Runtime configuration valid. Review candidate image versions, then run bash scripts/pull-images.sh and bash scripts/start.sh.\n'
