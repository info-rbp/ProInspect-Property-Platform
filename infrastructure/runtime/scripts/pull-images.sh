#!/usr/bin/env bash
# shellcheck source=common.sh
source "$(dirname -- "${BASH_SOURCE[0]}")/common.sh"
require_init
python3 "$ROOT/scripts/validate-pins.py"
all_compose pull
tmp="$(mktemp "$ROOT/.local/image-digests.XXXXXX")"
trap 'rm -f "$tmp"' EXIT
while IFS= read -r image; do
  digest="$(docker image inspect "$image" --format '{{join .RepoDigests ","}}')"
  test -n "$digest" || { echo "Missing registry digest for $image" >&2; exit 1; }
  printf '%s\t%s\n' "$image" "$digest" >> "$tmp"
done < <(all_compose config --images | sort -u)
mv "$tmp" "$ROOT/.local/image-digests.tsv"
echo "Pulled pinned images and recorded resolved registry digests in private .local/image-digests.tsv."
