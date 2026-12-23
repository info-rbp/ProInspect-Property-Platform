#!/usr/bin/env python3
"""Create and verify the checksum manifest for a runtime backup folder."""
from __future__ import annotations

import hashlib
import json
from pathlib import Path
import sys


def sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for block in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(block)
    return digest.hexdigest()


def collect(folder: Path) -> list[Path]:
    files = []
    for path in sorted(folder.rglob("*")):
        relative = path.relative_to(folder)
        if path.is_symlink():
            raise SystemExit(f"Refusing symlink in backup: {relative}")
        if not path.is_file():
            continue
        if relative.as_posix() in {"manifest.json", "SHA256SUMS"}:
            continue
        files.append(path)
    return files


def write(folder: Path, commit: str) -> None:
    if not (folder / "mariadb.sql.gz").is_file():
        raise SystemExit("Backup is missing mariadb.sql.gz")
    if not (folder / "proinspect_keycloak.dump").is_file() or not (folder / "proinspect_documenso.dump").is_file():
        raise SystemExit("Backup is missing isolated PostgreSQL database dumps")
    entries = []
    sums = []
    for path in collect(folder):
        relative = path.relative_to(folder).as_posix()
        digest = sha256(path)
        entries.append({"path": relative, "bytes": path.stat().st_size, "sha256": digest})
        sums.append(f"{digest}  {relative}")
    manifest = {
        "schemaVersion": 1,
        "createdAt": __import__("datetime").datetime.now(__import__("datetime").timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "gitCommit": commit,
        "encryption": "none-local-plaintext-or-remote-restic-encrypted",
        "scope": "MariaDB logical dump, PostgreSQL global roles and isolated Keycloak/Documenso database dumps; optional Keycloak realm export when identity profile is running. Native Frappe/app exports are added only through private app paths.",
        "files": entries,
    }
    (folder / "SHA256SUMS").write_text("\n".join(sums) + "\n")
    (folder / "manifest.json").write_text(json.dumps(manifest, indent=2) + "\n")
    print(f"Wrote backup manifest with {len(entries)} files")


def verify(folder: Path) -> None:
    manifest_path = folder / "manifest.json"
    if not manifest_path.is_file():
        raise SystemExit("Missing backup manifest.json")
    try:
        manifest = json.loads(manifest_path.read_text())
    except json.JSONDecodeError as exc:
        raise SystemExit(f"Invalid backup manifest: {exc}") from exc
    if manifest.get("schemaVersion") != 1:
        raise SystemExit("Unsupported backup manifest schemaVersion")
    files = manifest.get("files")
    if not isinstance(files, list) or not files:
        raise SystemExit("Backup manifest has no files")
    required = {"mariadb.sql.gz", "proinspect_keycloak.dump", "proinspect_documenso.dump"}
    seen = set()
    for entry in files:
        if not isinstance(entry, dict):
            raise SystemExit("Malformed manifest entry")
        relative = entry.get("path")
        if not isinstance(relative, str) or not relative or relative.startswith("/") or ".." in Path(relative).parts:
            raise SystemExit("Unsafe manifest path")
        if relative in seen:
            raise SystemExit("Duplicate manifest path")
        seen.add(relative)
        path = folder / relative
        if not path.is_file() or path.is_symlink():
            raise SystemExit(f"Missing backup file: {relative}")
        digest = sha256(path)
        if entry.get("bytes") != path.stat().st_size or entry.get("sha256") != digest:
            raise SystemExit(f"Checksum or size mismatch: {relative}")
    missing = required - seen
    if missing:
        raise SystemExit("Manifest missing required files: " + ", ".join(sorted(missing)))
    sums_path = folder / "SHA256SUMS"
    if sums_path.is_file():
        sums = {}
        for line in sums_path.read_text().splitlines():
            if not line.strip():
                continue
            digest, _, name = line.partition("  ")
            if name:
                sums[name] = digest
        if sums != {entry["path"]: entry["sha256"] for entry in files}:
            raise SystemExit("SHA256SUMS does not match manifest.json")
    print(f"Backup manifest and checksums verified: {len(files)} files")


if __name__ == "__main__":
    if len(sys.argv) < 3 or sys.argv[1] not in {"write", "verify"}:
        raise SystemExit("Usage: backup-manifest.py write <dir> <git-commit> | verify <dir>")
    target = Path(sys.argv[2]).resolve()
    if sys.argv[1] == "write":
        if len(sys.argv) != 4:
            raise SystemExit("Commit is required")
        write(target, sys.argv[3])
    else:
        verify(target)
