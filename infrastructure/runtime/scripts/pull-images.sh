#!/usr/bin/env bash
source "$(dirname -- "${BASH_SOURCE[0]}")/common.sh"
require_init
tunnel_compose pull
tmp="$(mktemp "$ROOT/.local/image-digests.XXXXXX")"
trap 'rm -f "$tmp"' EXIT
while IFS= read -r image; do
  digest="$(docker image inspect "$image" --format '{{join .RepoDigests ","}}')"
  test -n "$digest" || { echo "Missing registry digest for $image" >&2; exit 1; }
  printf '%s\t%s\n' "$image" "$digest" >> "$tmp"
done < <(tunnel_compose config --images | sort -u)
mv "$tmp" "$ROOT/.local/image-digests.tsv"
echo "Pulled images and recorded resolved registry digests. Review and pin before installing applications."
