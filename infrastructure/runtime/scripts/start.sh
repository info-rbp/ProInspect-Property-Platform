#!/usr/bin/env bash
# shellcheck source=common.sh
source "$(dirname -- "${BASH_SOURCE[0]}")/common.sh"
require_init
compose config --quiet
compose up -d --pull never --wait --wait-timeout 240
bash "$ROOT/scripts/smoke.sh"
