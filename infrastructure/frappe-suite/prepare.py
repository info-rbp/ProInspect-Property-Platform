"""Fetch only exact upstream revisions into a fresh build context."""
from pathlib import Path
import argparse
import json
import shutil
import subprocess

HERE = Path(__file__).resolve().parent
LOCK = json.loads((HERE / "sources.lock.json").read_text())


def git(*args):
    return subprocess.check_output(["git", *map(str, args)], text=True).strip()


def fetch(name, dest):
    app = LOCK[name]
    git("init", dest)
    git("-C", dest, "remote", "add", "origin", app["url"])
    git("-C", dest, "fetch", "--depth=1", "origin", app["sha"])
    git("-C", dest, "checkout", "-b", "pi-" + app["sha"], "FETCH_HEAD")
    if git("-C", dest, "rev-parse", "HEAD") != app["sha"]:
        raise RuntimeError(f"{name}: unexpected revision")
    if app.get("submodules"):
        git("-C", dest, "submodule", "update", "--init", "--recursive", "--depth=1")
        for submodule, revision in app["submodules"].items():
            if git("-C", dest / submodule, "rev-parse", "HEAD") != revision:
                raise RuntimeError(f"{name}/{submodule}: unexpected revision")


def main():
    p = argparse.ArgumentParser()
    p.add_argument("context", type=Path)
    p.add_argument("--role", choices=["suite", "mailroom"], required=True)
    args = p.parse_args()
    root = args.context.resolve()
    root.mkdir(parents=True, exist_ok=False)
    apps = root / "upstream"
    apps.mkdir()
    framework = "suite_framework" if args.role == "suite" else "frappe"
    fetch(framework, apps / "frappe")
    for name in (["suite"] if args.role == "suite" else ["insights", "mailroom"]):
        fetch(name, apps / name)
    fetch("frappe_docker", root / "docker")
    shutil.copy(HERE / "Containerfile", root / "Containerfile")
    shutil.copy(HERE / "sources.lock.json", root / "sources.lock.json")
    # Keep the upstream Dockerfiles (SFU and recorder) available as exact source builds.
    print(f"Prepared {args.role}: {root}")


if __name__ == "__main__":
    main()
