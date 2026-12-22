#!/usr/bin/env bash
source "$(dirname -- "${BASH_SOURCE[0]}")/common.sh"
require_init
compose config --quiet
compose up -d --pull never --wait --wait-timeout 240
bash "$ROOT/scripts/smoke.sh"
