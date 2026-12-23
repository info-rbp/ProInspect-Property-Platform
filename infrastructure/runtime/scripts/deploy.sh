#!/usr/bin/env bash
# shellcheck source=common.sh
source "$(dirname -- "${BASH_SOURCE[0]}")/common.sh"
# Explicitly selected source-controlled update; never auto-execute arbitrary public PR code.
target="${1:-}"
[[ "$target" =~ ^[0-9a-f]{40}$ ]] || { echo "Usage: bash scripts/deploy.sh <reviewed main commit SHA>" >&2; exit 1; }
repo="$(git rev-parse --show-toplevel)"
test "$(git -C "$repo" remote get-url origin)" = "https://github.com/info-rbp/ProInspect-Property-Platform.git" || { echo "Verify the intended origin; expected HTTPS clone URL." >&2; exit 1; }
test "$(git -C "$repo" branch --show-current)" = main
git -C "$repo" diff --quiet
git -C "$repo" diff --cached --quiet
git -C "$repo" fetch origin main
test "$(git -C "$repo" rev-parse origin/main)" = "$target" || { echo "Reviewed commit is not current origin/main." >&2; exit 1; }
git -C "$repo" merge --ff-only "$target"
# No automatic image pulls, destructive volume changes or application migrations.
exec bash "$ROOT/scripts/start.sh"
