#!/usr/bin/env bash
# Disposable GitHub Actions install only; no mail, scheduling, meetings or application tests.
set -euo pipefail
[[ "${GITHUB_ACTIONS:-}" == true && "${RUNNER_ARCH:-}" == ARM64 ]] || { echo "ARM64 CI only" >&2; exit 1; }
role="${1:?suite or mailroom}"
case "$role" in suite) apps=(suite); expected="frappe suite";; mailroom) apps=(insights mailroom); expected="frappe insights mailroom";; *) exit 2;; esac
cd "$(dirname "$0")"
export SITE_NAME="pi-suite-ci.localhost" APP_IMAGE="proinspect/${role}:ci"
export DB_ROOT_PASSWORD="$(openssl rand -hex 32)"
password="$(openssl rand -hex 32)"
echo "::add-mask::$DB_ROOT_PASSWORD"
echo "::add-mask::$password"
project="pi-${role}-ci-$(openssl rand -hex 6)"
dc() { docker compose -p "$project" -f compose.yaml "$@"; }
trap 'dc down --volumes --remove-orphans' EXIT
dc config --quiet
dc up -d --wait mariadb redis-cache redis-queue
dc run --rm configure
dc run --rm --no-deps backend bench new-site "$SITE_NAME" --db-host mariadb --db-root-password "$DB_ROOT_PASSWORD" --admin-password "$password" --mariadb-user-host-login-scope=%
for app in "${apps[@]}"; do dc run --rm --no-deps backend bench --site "$SITE_NAME" install-app "$app"; done
dc run --rm --no-deps backend bench --site "$SITE_NAME" migrate
dc run --rm --no-deps backend bench --site "$SITE_NAME" list-apps
for app in $expected; do
  dc run --rm --no-deps backend bench --site "$SITE_NAME" list-apps | grep -E "^$app[[:space:]]"
done
