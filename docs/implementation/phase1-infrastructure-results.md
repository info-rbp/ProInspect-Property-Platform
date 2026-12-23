# Phase 1 infrastructure results and migration runbook

23 December 2026 · branch `phase1/infrastructure-consolidation` · **Candidate only. Deployment blocked pending ARM64 acceptance and rehearsed recovery.**

The current site remains on the historical image. Inspection found six running application containers and five shared services. No container, volume, network, credential, database or site was changed. No build, workflow dispatch, commit, push, merge, Keycloak or Documenso installation occurred. The original work package and verified-build.json remain unchanged.

> **Reconciliation note (2026-12-23 Phase 1 closeout):** This file preserves the earlier INF work evidence and detailed migration runbook. Later closeout changes supersede its release-workflow description: `.github/workflows/build-frappe.yml` now publishes only immutable `sha-<commit>` tags from the candidate channel and separates protected `accept`/`approve` jobs (no rebuild, `16-dev` not touched by candidate). Earlier ShellCheck findings in runtime scripts were fixed; ShellCheck now exits 0. Additional candidate work (Keycloak/Documenso profiles, staged `proinspect_connect`, shared packages, backup manifests, 24-step deployment sequence) and current local evidence/blockers are recorded in [phase1-closeout-results.md](phase1-closeout-results.md), [phase1-acceptance-report.md](phase1-acceptance-report.md) and the [registers](../registers/README.md). No live runtime evidence is added by this note.

## Change inventory

| Files relative to the repository root | Change |
| --- | --- |
| `infrastructure/frappe/Containerfile`, `infrastructure/frappe/apps.json` | Modified build inputs and runtime image |
| `infrastructure/frappe/sources.lock.json`, `infrastructure/frappe/python.lock`, `infrastructure/frappe/lock.py` | Added candidate metadata, 223 observed ARM64 distributions, audit and compilation gates |
| `infrastructure/frappe/phase1.py`, `infrastructure/frappe/test_phase1.py` | Added Flow supervisor guard, site probes and offline regression tests |
| `infrastructure/frappe/patches/fix_helpdesk_email_import.py`, `infrastructure/frappe/patches/fix_helpdesk_tag_color.py` | Modified repeat and source-drift checks |
| `infrastructure/frappe/README.md`, `infrastructure/frappe/compatibility.md` | Updated references and compatibility register |
| `infrastructure/runtime/compose.frappe.yaml`, `infrastructure/runtime/frappe.env.example` | Added permanent application topology and public template |
| `infrastructure/runtime/scripts/frappe.py`, `infrastructure/runtime/scripts/frappe_ci.py` | Added operator commands and disposable acceptance automation |
| `.github/workflows/build-frappe.yml` | Modified manual ARM64 build, acceptance, publication and evidence |
| `.github/workflows/foundation-ci.yml`, `.github/workflows/runtime-check.yml`, `.github/workflows/worker-build-check.yml` | Updated action pins |
| `docs/implementation/phase1-infrastructure-results.md` | Added this evidence, checklist and runbook |

The pre-existing untracked `docs/implementation/phase1-infrastructure-consolidation.md` is an input. The private prompt stays ignored.

## Implementation and decisions

1. **INF-01**. The final Debian stage installs procps and returns to frappe. Observed runtime identity is UID 1000, GID 0. The candidate lifecycle file matches the installed file byte for byte. Its serve path calls _stop before _prepare. The launcher holds an inherited exclusive file lock, requires managed ownership, checks file types and refuses a live listener before clearing stale PID and socket files. It never signals a recorded PID. Independent PID namespaces remain in place. A dedicated foreground `bench flow-server serve` uses supervisor mode in the environment and common configuration before install or migration. Docker restarts on exit. A hung but running daemon needs operator intervention. Never run a second manual daemon.
2. **INF-02**. Retain project `proinspect-frappe`, external volume `proinspect-frappe_sites`, external network `proinspect-runtime-frappe`, alias `frappe-frontend`, and site `test-frappe.proinspect.systems`. The new `proinspect-frappe_flow-runtime` contains disposable socket state at `/home/frappe/frappe-bench/flow-server`. The persistent sites volume retains bench Flow data, site secrets and private sessions/extensions. The shared project remains `proinspect-runtime`. Its mariadb-data, redis-queue-data, postgres-data and mailpit-data declarations are unchanged. MariaDB remains at mariadb:3306 with utf8mb4, utf8mb4_unicode_ci, skipped client handshake and snapshot isolation off. Redis uses redis-cache and redis-queue on 6379. The only application binding defaults to 127.0.0.1:8081 targeting 8080. FRAPPE_PLATFORM defaults to linux/arm64. AMD64 requires a separate tested digest and dependency review.
3. **INF-03**. Run 51263508606 yielded the Docker checkout and build/base digests. The historical app Git directories were stripped. The logs and available image metadata did not establish all seven historical commits. Six release tags and a newly resolved Telephony develop commit form a candidate. Each source declares the requested version. Flow 0.1.31 comes from the Framework flow/harness subtree. The build fetches exact commits into shallow local Git mirrors, redirects Bench clones to synthetic branches, and checks every HEAD, version and Python distribution before patching. UV and pip receive constraints. The Docker checkout is independently verified. Supporting service digests came from the local image inventory. CI consumes the MariaDB and Redis pins. Existing shared service tags were left intact. Python artifacts lack hash pins, apt indexes and procps can move, and upstream JavaScript tooling, optional downloads and generated assets are not guaranteed bit-reproducible.
4. **INF-04**. One manual native ARM64 job keeps the original per-app builds, resource diagnostics and loaded image. It releases the temporary builder before testing. A random project uses generated credentials, isolated volumes, its own network, no published ports, and disposable MariaDB and Redis. Configuration checks reject external resources. Cleanup in finally targets only that project. Failures report service states and exception classes without raw site logs. The build log is retained three days. The workflow compares the candidate ID before and after tests, tags that ID, pushes the commit tag, records a digest and then pushes 16-dev. No rebuild occurs.
5. **INF-05**. The Python CLI uses the existing macOS-compatible shell initialization. Changes require --apply. Image, volume and site checks, maintenance, host backups, checksum validation, migration evidence, recovery confirmation and post-change health are separate gates. The last accepted local image is recorded in ignored .local/frappe-deployed.json. CLI backup folders contain sensitive material. Use encrypted local storage, restrict access and keep an approved independent copy. A checksum verifies integrity against a trusted manifest. It cannot prove restorability.
6. **INF-06**. Verified official releases, commit IDs and Node 24 action metadata for [checkout v7.0.1](https://github.com/actions/checkout/releases/tag/v7.0.1), [setup-node v7.2.0](https://github.com/actions/setup-node/releases/tag/v7.2.0) and [upload-artifact v7.0.2](https://github.com/actions/upload-artifact/releases/tag/v7.0.2). Contents remain read-only. Package write is confined to the combined build/test/publish job. Splitting publication would require transferring the large image between runners. Registry login occurs after acceptance.
7. **INF-07**. Both Helpdesk patches remain active. Telephony precedes Helpdesk. The email patch verifies the destination export. The Tag patch checks standard field type/options and duplicate custom fields. Both are applied twice during compilation. Changed sources require review.

## Evidence actually collected

| Check | Result |
| --- | --- |
| Branch, status, historical log, image metadata, installed lifecycle/client, Bench clone flags and Compose inspection | Passed read-only inspection. Existing backend reports /usr/bin/ps, procps-ng 4.0.4 and flow 0.1.31. These are historical runtime observations. |
| Upstream commit fetches, local mirror clones using Bench flags and source versions | All seven matched candidate SHAs and declared versions. Framework lifecycle SHA-256 c4d0d96426ad8791a6af57bfa56e70e884fc6cb5b6283a4b351edc440b50954e matched installed source. |
| Patch replay on candidate source | Email passed. Initial second Tag pass failed because the guard counted wrapper fields. Corrected to check original source. Both repeated successfully. |
| Foundation npm test | 5/5 passed on Node 24.14.1 and 22.23.2. |
| Locked npm install, Worker build and prebuilt deploy dry run | Passed in an isolated HEAD export with synthetic bindings. Node 24 produced an engine warning. Build and dry run also passed on supported Node 22. No deployment. |
| Python regression suite, lock audit and compilation | 6/6 passed, including live Unix listener refusal, stale files, unknown PID, patch behavior, checksum corruption and isolation. Static lock audit and compileall passed. Ruff F/E9 initially flagged two unused imports, removed and passed on rerun. |
| JSON and YAML | 23 JSON and 7 YAML files parsed. System Ruby Psych rejected the existing shared Compose inline volume syntax. PyYAML and Docker Compose accepted it. |
| Docker preflight and Compose | Passed shared, application and generated CI configuration validation. Verified the actual backend mount, original local tags, network and historical digest with a temporary env file. Mutable tag rejected. All eleven mutation modes refused missing --apply. |
| Shell validation | bash -n passed 12 scripts and sh -n passed postgres-init.sh. ShellCheck returned 1 for existing SC2086, SC2337 and SC2034 findings in monitor.sh, smoke.sh and start-tunnel.sh. Reproduced on clean HEAD, which also lacked ignored backup.env. No shared scripts were changed. |
| Workflow and repository | actionlint and git diff --check passed. Reviewed destructive operations and secret handling. Runtime private paths are ignored. No live cleanup command was issued. |

## Outstanding gates

- No candidate image was built or published. The work order prohibits remote builds and Docker changes. The local engine reported about 4 GB RAM and the host about 4.9 GiB free at preflight. Recheck capacity before pulling or backing up. Prior local builds exhausted memory.
- The integrated Bench build, dependency resolver, procps installation, runtime UID/socket modes, site hooks, migration, scheduler, queue jobs, callbacks, event relay, HTTP routes, Flow restart, backup, restore, upgrades, rollback and GHCR publication remain unexecuted. The historical build digest must never be used as the candidate.
- Acceptance uses a synthetic Redis event and an authenticated invalid callback to exercise dispatch without executing a business tool. A full model run, token streaming, tool execution and browser subscription require a separately approved provider, credentials and disposable test data.
- The operator path expects existing shared infrastructure, the existing external sites volume and generated alphanumeric MariaDB root credential format. The backup gate requires a full native SQL gzip and public/private tar set. Encrypted or customized archive formats need separate recovery verification. File restoration overlays archives. Reconcile any later files in an isolated recovery copy first. Do not resume writes on discrepancies.
- GitHub runner limits and registry permissions remain external dependencies. A forced runner termination may bypass finally. Only disposable hosted runners should run this acceptance job.

## Safe repeatable checks

From the repository root, with Node 22 selected, run the following.

```bash
npm test
python3 infrastructure/frappe/lock.py audit
python3 infrastructure/frappe/test_phase1.py
python3 -m compileall -q infrastructure/frappe infrastructure/runtime/scripts
python3 infrastructure/runtime/scripts/frappe_ci.py --validate
python3 infrastructure/runtime/scripts/frappe.py plan
bash infrastructure/runtime/scripts/preflight.sh
for f in infrastructure/runtime/scripts/*.sh; do bash -n "$f" || exit 1; done
sh -n infrastructure/runtime/database/postgres-init.sh
actionlint
git diff --check
```

## Acceptance checklist before cutover

Only a separately authorized manual ARM64 build may produce the candidate. The workflow runs the following on its disposable runner after loading the image.

```bash
docker image inspect proinspect/frappe:ci-arm64 --format '{{.Os}}/{{.Architecture}} {{.Id}}'
python3 -u infrastructure/runtime/scripts/frappe_ci.py --apply
```

- [ ] Confirm image imports, assets, ps, Flow version, locked sources and Python packages.
- [ ] Confirm new-site hooks, two install passes and the exact installed set via frappe.get_installed_apps(). Check Helpdesk priorities, status, category, SLA and Tag metadata.
- [ ] Require migration progress for all seven apps and no lost DocTypes.
- [ ] Require backend and frontend pong, Socket.IO handshake, scheduler lock and enabled state, both queues processing jobs, all five socket clients, callback rejection and authenticated dispatch, Redis event delivery and repeat health after Flow restart.
- [ ] Confirm Desk, HRMS, CRM, Helpdesk and Insights entry points. Redirects and 401/403 are allowed. ERPNext uses Desk and Telephony is checked as an installed dependency.
- [ ] Require backup generation, restoration into test-restore.localhost, matching DocTypes, default records and cleanup. Record the tested image ID and GHCR digest. Rehearse the intended rollback against isolated infrastructure before using --recovery-tested.

## Migration and deployment commands

Run only during an authorized maintenance window after acceptance. Retain the original .local/frappe_docker directory, proinspect.env, both Compose files and historical local image. Preserve existing private files. Do not use down, prune, volume removal or a new project name. The following Bash commands start in the repository root. Enter only a registry digest from the accepted build summary.

```bash
cd infrastructure/runtime
set -euo pipefail
python3 scripts/frappe.py init --apply
select_frappe_digest() {
  local digest
  read -r -p 'GHCR digest including sha256 prefix: ' digest
  [[ "$digest" =~ ^sha256:[0-9a-f]{64}$ ]] || return 1
  export FRAPPE_IMAGE="ghcr.io/info-rbp/proinspect-frappe@$digest"
  python3 - <<'PY'
import os
from pathlib import Path
p = Path('.local/frappe.env')
lines = [s for s in p.read_text().splitlines() if not s.startswith('FRAPPE_IMAGE=')]
p.write_text('\n'.join(lines + ['FRAPPE_IMAGE=' + os.environ['FRAPPE_IMAGE']]) + '\n')
PY
}
select_frappe_digest
python3 scripts/frappe.py validate
python3 scripts/frappe.py status
python3 scripts/frappe.py inspect
python3 scripts/frappe.py pull --apply
python3 scripts/frappe.py shared --apply
python3 scripts/frappe.py backup --apply
python3 scripts/frappe.py upgrade --apply --recovery-tested
python3 scripts/frappe.py health
curl -fsS -H 'Host: test-frappe.proinspect.systems' http://127.0.0.1:8081/api/method/ping
```

Shared startup uses existing local images and avoids recreating services. Upgrade stops public and background writers, enables maintenance, stops managed Flow if present and makes another backup. Record the printed backup ID and original image ID. The configurator writes supervisor ownership and routing before Flow starts. The backend migrates before workers and frontend return. Stop on failure and keep access closed until recovery is confirmed.

For an unchanged accepted image, use `python3 scripts/frappe.py start --apply`. For a separately approved same-image migration, use `python3 scripts/frappe.py migrate --apply --recovery-tested`. Only on an intentionally empty, pre-provisioned development volume may an operator run `python3 scripts/frappe.py new --apply --confirm-site test-frappe.proinspect.systems`. It refuses an existing site. The generated admin file applies only to a new site. Use `python3 scripts/frappe.py install --apply` for explicitly approved missing apps on a candidate site. Neither command is part of the existing-site cutover.

For a provider-free operational smoke test run `python3 scripts/frappe.py health`. For an approved restart drill on the accepted deployment run the following.

```bash
docker compose -p proinspect-frappe --env-file .local/frappe.env -f compose.frappe.yaml restart flow
docker compose -p proinspect-frappe --env-file .local/frappe.env -f compose.frappe.yaml up -d --no-deps --wait --wait-timeout 120 flow
python3 scripts/frappe.py health
```

## Rollback and recovery

Work from infrastructure/runtime in the same Bash session. Keep the failed deployment's backup and protect .local/backups/frappe outside Docker. Verify spare space, matching image ID, site identity, backup manifest and independent recovery evidence. Never restore unrelated records. An image change cannot reverse a schema change.

**Image only** is allowed solely between compatible managed releases after confirming schema compatibility. Select the prior tested digest.

```bash
select_frappe_digest
python3 scripts/frappe.py pull --apply
python3 scripts/frappe.py rollback --apply --schema-compatible
python3 scripts/frappe.py health
```

**Database recovery** replaces current data. Freeze writes, obtain explicit authorization and select the exact managed digest recorded for the pre-change backup. The restore command takes another safety backup before invoking forced native restore. It requires a functioning backend and accessible database.

```bash
select_frappe_digest
python3 scripts/frappe.py pull --apply
read -r -p 'Pre-change backup folder ID: ' BACKUP_ID
python3 scripts/frappe.py restore --apply --recovery-tested --backup-id "$BACKUP_ID" --confirm-site test-frappe.proinspect.systems
python3 scripts/frappe.py health
```

**First-cutover recovery** uses the historical image and local Compose definitions. Select the original quiesced backup from the upgrade. This path checks the retained tag, resources and matching image before replacement. It restores common configuration and private Flow state. Original Flow limitations return. The old image has no managed health helper.

```bash
export FRAPPE_IMAGE="ghcr.io/info-rbp/proinspect-frappe@$(python3 -c 'import json; print(json.load(open("../frappe/verified-build.json"))["digest"])')"
read -r -p 'Historical backup folder ID: ' BACKUP_ID
python3 scripts/frappe.py restore --legacy --apply --recovery-tested --backup-id "$BACKUP_ID" --confirm-site test-frappe.proinspect.systems
python3 scripts/frappe.py status
python3 scripts/frappe.py inspect
curl -fsS -H 'Host: test-frappe.proinspect.systems' http://127.0.0.1:8081/api/method/ping
```

Keep using the original local Compose pair after historical recovery. The candidate env file remains staged. If the backend cannot start, the safety backup fails, the original tag is lost, or checksums disagree, leave traffic disabled. Recover from a verified independent copy in isolated infrastructure, reconcile site configuration and encryption keys, and repeat acceptance before any cutover. Never delete the original volumes to resolve a startup failure.
