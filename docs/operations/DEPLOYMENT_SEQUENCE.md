# Phase 1 deployment sequence (24 steps)

Status: runbook only. Nothing in this document was executed against a live site, remote registry or Cloudflare account during the 2026-12-23 Phase 1 closeout. Current evidence and blockers are recorded in [phase1-closeout-results.md](../implementation/phase1-closeout-results.md) and the [32-check acceptance report](../implementation/phase1-acceptance-report.md).

Scope: Frappe and runtime sequence only. The Cloudflare Worker deployment is independent and is documented in [CLOUDFLARE_DEPLOYMENT.md](CLOUDFLARE_DEPLOYMENT.md).

Run every code block in **Bash** (`bash`), not the macOS default zsh:

```bash
bash --version
```

Run the numbered blocks sequentially in one Bash session: step 2 changes to the repository checkout, and later steps change to `infrastructure/runtime` where shown. Use synthetic data only. Never commit `.env`, `.local/`, credentials, certificates, dumps or private logs. Never run `docker compose down -v`, `docker volume prune`, `docker system prune` or reinstall the existing site. Stop at any failed gate and record the result rather than continuing.

1. **Authorize the change window and confirm unresolved blockers.** Obtain owner authorization for the maintenance window, confirm the canonical domain decision (`proinspect.system` versus `proinspect.systems`) recorded for any DNS or hostname change, name the rollback owner, and review the open blockers in [OPEN_BLOCKERS_REGISTER.md](../registers/OPEN_BLOCKERS_REGISTER.md). Do not proceed to remote build, identity/signing runtime, DNS cutover or site cutover without that authorization.

2. **Confirm the reviewed commit and preserved historical baseline.**

   ```bash
   cd "$HOME/Development/ProInspect-Property-Platform"
   git status --short
   git log -1 --oneline
   git diff --quiet HEAD -- infrastructure/frappe/verified-build.json \
     && echo "Verified baseline file unchanged"
   python3 -c 'import json; d=json.load(open("infrastructure/frappe/verified-build.json")); print(d["digest"], d["source_commit"], d["workflow_run_id"])'
   ```

   The historical record must remain digest `sha256:5e043088f96e9d177ed5323053222db2b4213b5d84dc306d87cadc818999774c`, commit `b596cff7dc295b803d1ab4000aaed814d1344e05`, run `51263508606`. Do not overwrite it with candidate evidence.

3. **Protect private state outside the repository and record the current runtime read-only.** Use an encrypted external location for the copy; keep permissions owner-only.

   ```bash
   umask 077
   private_copy="$HOME/proinspect-private-backups/$(date -u +%Y%m%dT%H%M%SZ)"
   mkdir -p "$private_copy"
   cp -Rp infrastructure/runtime/.env "$private_copy/env"
   cp -Rp infrastructure/runtime/.local "$private_copy/local"
   docker ps --format 'table {{.Names}}\t{{.Image}}\t{{.Status}}' > "$private_copy/containers-before.txt"
   docker volume ls --format '{{.Name}}' > "$private_copy/volumes-before.txt"
   docker image ls --digests --format '{{.Repository}}:{{.Tag}} {{.Digest}}' > "$private_copy/images-before.txt"
   ```

   Preserve existing containers `proinspect-frappe` and `proinspect-runtime`, network `proinspect-runtime-frappe`, volume `proinspect-frappe_sites`, site `test-frappe.proinspect.systems`, and the 11 GB Frappe image layers. Do not delete volumes or prune Docker.

4. **Run the complete local static and unit verification suite on the reviewed commit.**

   ```bash
   npm ci --no-audit --no-fund
   npm test
   npm run build:apps
   env PROINSPECT_D1_DATABASE_ID=00000000-0000-4000-8000-000000000001 \
     PROINSPECT_D1_DATABASE_NAME=build-check-only \
     PROINSPECT_R2_BUCKET_NAME=build-check-only CI=true npm run build
   python3 infrastructure/runtime/scripts/validate-pins.py
   python3 infrastructure/runtime/scripts/validate-compose.py
   python3 infrastructure/frappe/lock.py audit
   python3 infrastructure/frappe/test_phase1.py
   python3 -m unittest discover -s services/frappe/proinspect_connect/tests -p 'test_*.py'
   python3 -m compileall -q infrastructure/frappe infrastructure/runtime/scripts services/frappe/proinspect_connect
   for script in infrastructure/runtime/scripts/*.sh; do bash -n "$script" || exit 1; done
   sh -n infrastructure/runtime/database/postgres-init.sh
   shellcheck -x infrastructure/runtime/scripts/*.sh
   actionlint
   git diff --check
   node scripts/phase1-acceptance.mjs --check
   ```

5. **Verify GitHub gates and protected environments.** In the repository settings confirm `frappe-accepted` and `frappe-approved` exist with required reviewers and no public bypass. Confirm Foundation CI and Runtime Check are green for the reviewed commit. Do not register or weaken an environment merely to make a workflow pass.

6. **Dispatch only the authorized candidate channel (candidate publication is immutable).** Push to `main` triggers a candidate build; an authorized operator may instead dispatch it explicitly:

   ```bash
   gh workflow run build-frappe.yml --ref main -f channel=candidate
   gh run list --workflow build-frappe.yml --limit 5
   ```

   Wait for completion and read the run summary artifact `frappe-candidate-digest-<run-id>`. Record the tested image ID, immutable `sha-<commit>` reference and digest. Confirm that `16-dev` was not modified by this job. No image was built or pushed during the Phase 1 closeout run.

7. **Require host capacity before pulling or building anything.** The configured minimums are Linux containers, at least 6 GiB Docker memory and at least 12 GiB free host disk near the checkout; the runtime README recommends roughly 16 GB RAM for the combined stack.

   ```bash
   cd infrastructure/runtime
   bash scripts/capacity.sh --require
   ```

   If this fails, stop. Free disk or increase Docker memory through approved host administration. Do not prune existing Frappe images to recover space.

8. **Record service identity and preserve existing project/network names.**

   ```bash
   docker inspect --format '{{.Name}} {{.Config.Image}}' proinspect-frappe proinspect-runtime 2>/dev/null || true
   docker network inspect proinspect-runtime-frappe --format '{{.Name}}' 2>/dev/null || true
   docker volume inspect proinspect-frappe_sites --format '{{.Name}}' 2>/dev/null || true
   ```

   The shared runtime projects remain `proinspect-runtime` and `proinspect-frappe`; the Flow socket volume is disposable `proinspect-frappe_flow-runtime`; site data remains in `proinspect-frappe_sites`.

9. **Accept the existing digest behind the protected acceptance environment.** No rebuild occurs in this job.

   ```bash
   read -r -p 'Candidate digest (sha256:...): ' DIGEST
   [[ "$DIGEST" =~ ^sha256:[0-9a-f]{64}$ ]] || { echo "Invalid digest" >&2; exit 1; }
   gh workflow run build-frappe.yml --ref main -f channel=accept -f digest="$DIGEST"
   gh run list --workflow build-frappe.yml --limit 5
   ```

   Record the acceptance artifact and reviewer evidence. If review requires changes, return to step 6; never move a tag to bypass review.

10. **Promote the approved digest to `16-dev` only through the protected approval environment.** The promotion uses `imagetools create` on the immutable digest and does not rebuild; the site deployment in steps 11 and 22 uses the digest directly.

    ```bash
    gh workflow run build-frappe.yml --ref main -f channel=approve -f digest="$DIGEST"
    gh run list --workflow build-frappe.yml --limit 5
    ```

    Confirm in the workflow summary that `16-dev` resolves to the approved digest. If approval is denied, keep the accepted digest and do not promote.

11. **Configure the candidate Frappe environment with the accepted digest and inspect it without applying changes.**

    ```bash
    cd infrastructure/runtime
    bash -c '
      set -euo pipefail
      python3 scripts/frappe.py init --apply
      select_frappe_digest() {
        local digest
        read -r -p "Accepted GHCR digest including sha256 prefix: " digest
        [[ "$digest" =~ ^sha256:[0-9a-f]{64}$ ]] || return 1
        export FRAPPE_IMAGE="ghcr.io/info-rbp/proinspect-frappe@$digest"
        python3 - <<"PY"
import os
from pathlib import Path
p = Path(".local/frappe.env")
lines = [s for s in p.read_text().splitlines() if not s.startswith("FRAPPE_IMAGE=")]
p.write_text("\n".join(lines + ["FRAPPE_IMAGE=" + os.environ["FRAPPE_IMAGE"]]) + "\n")
PY
      }
      select_frappe_digest
      python3 scripts/frappe.py validate
      python3 scripts/frappe.py status
      python3 scripts/frappe.py inspect
    '
    ```

    Keep the historical local tag `proinspect/frappe:16-verified-baseline` and the historical Compose pair for recovery.

12. **Pull only the accepted candidate image after the capacity gate passes, and verify architecture and identity.**

    ```bash
    cd infrastructure/runtime
    python3 scripts/frappe.py pull --apply
    FRAPPE_IMAGE="$(python3 - <<'PY'
from pathlib import Path
for line in Path(".local/frappe.env").read_text().splitlines():
    if line.startswith("FRAPPE_IMAGE="):
        print(line.split("=", 1)[1])
        break
PY
)"
    [[ "$FRAPPE_IMAGE" == ghcr.io/info-rbp/proinspect-frappe@sha256:* ]] || { echo "FRAPPE_IMAGE is not an accepted digest reference" >&2; exit 1; }
    docker image inspect "$FRAPPE_IMAGE" --format '{{.Os}}/{{.Architecture}} {{.Id}}'
    ```

    Confirm `linux/arm64` unless a separately tested AMD64 digest and dependency review were approved. Confirm no existing image or volume was removed.

13. **Initialize/validate local runtime configuration, pins and optional Compose profiles.** This preserves an existing `.env` and appends only missing keys with locally generated credentials.

    ```bash
    bash scripts/init.sh
    python3 scripts/validate-pins.py
    python3 scripts/validate-compose.py
    bash scripts/preflight.sh
    ```

    Review `infrastructure/runtime/compose.yaml`, `compose.tunnel.yaml`, pinned image digests and `.env.example` placeholders. Do not print `.env` or `.local/` secrets.

14. **Pull pinned supporting images only when authorized and capacity permits.** This includes the identity and signing pins and writes resolution evidence to ignored `.local/image-digests.tsv`.

    ```bash
    bash scripts/pull-images.sh
    sed -n '1,20p' .local/image-digests.tsv
    ```

    Never replace a tested digest with a moving tag. This step does not start services.

15. **Start or verify the base shared runtime without destructive changes.**

    ```bash
    bash scripts/start.sh
    bash scripts/smoke.sh
    bash scripts/monitor.sh
    ```

    `start.sh` uses the existing volumes and never removes them. `smoke.sh` checks MariaDB, both PostgreSQL roles/databases, cross-database denial, Redis cache/queue and Mailpit. If the existing stack was already running and healthy, record evidence and avoid unnecessary restarts.

16. **Verify remote candidate site acceptance evidence before touching the existing site.** In the successful ARM64 candidate workflow run, confirm the disposable site job `Exercise disposable site acceptance and restore` passed (`python3 -u infrastructure/runtime/scripts/frappe_ci.py --apply`), the tested image ID matched before/after, and the run records evidence for Flow server, workers, scheduler, callback auth, Redis event, Desk/HRMS/CRM/Helpdesk/Insights routes, the complete intended application set from `sources.lock.json` (all pinned upstream apps plus local apps such as `proinspect_connect`, installed twice and migrated), backup and restore. If evidence is missing, rerun only the disposable hosted workflow job; do not experiment on the existing site. The candidate is not authorized for site cutover if the local app is missing or the installed app set does not match the manifest.

17. **Bring up the local Keycloak identity profile and run synthetic integration checks only after step 7 capacity and step 1 authorization.**

    ```bash
    cd infrastructure/runtime
    bash scripts/setup-keycloak.sh --apply --with-test-fixtures
    bash scripts/test-keycloak-integration.sh
    ```

    The tests cover OIDC discovery, unauthenticated rejection, invalid-credential rejection, `proinspect-web` direct-grant denial, least-privilege clients, and a synthetic `proinspect-test` token carrying the technical `platform-user` realm role. Secrets stay in ignored `.local/` files. No real users or passwords are created. Not executed during the 2026-12-23 closeout.

18. **Bring up the local Documenso signing profile with the synthetic local certificate and run configuration checks only after authorization.**

    ```bash
    bash scripts/setup-documenso.sh --apply
    bash scripts/test-documenso-integration.sh
    ```

    Then access `https://test-sign.proinspect.systems` only through the authorized private route, create a unique private administrator, configure the webhook to `https://test-frappe.proinspect.systems/api/method/proinspect_connect.api.webhooks.documenso` using the local `DOCUMENSO_WEBHOOK_SECRET` without printing it, and use synthetic documents only. The self-signed certificate is development-only; real signing requires an approved certificate outside Git. Full signing lifecycle remains a separate gated test. Not executed during the closeout.

19. **Verify custom Frappe app inclusion and SSO gating before cutover.** `services/frappe/proinspect_connect` is included in the candidate build inputs via `infrastructure/frappe/sources.lock.json` `localApps`; no separate manual image build or staged-only install is required. Do not install it on the existing historical site outside the authorized candidate upgrade, and do not apply SSO against an unapproved site. Confirm the accepted candidate digest was built from this lock and passed step 16 acceptance for the full app set:

    ```bash
    cd infrastructure/runtime
    python3 - <<'PY'
import json
from pathlib import Path
lock = json.loads(Path("../frappe/sources.lock.json").read_text())
print("upstream:", [app["name"] for app in lock["apps"]])
print("local:", [app["name"] for app in lock.get("localApps", [])])
assert any(app["name"] == "proinspect_connect" for app in lock.get("localApps", []))
PY
    ```

    During step 22 `frappe.py upgrade --apply --recovery-tested` runs `stack.install()` and `stack.migrate()` for every app in the manifest (including `proinspect_connect`), then verifies records. Only after the candidate cutover and step 23 health checks, with separate authorization, configure the native Keycloak Social Login Key against that approved candidate backend in the maintenance window:

    ```bash
    bash scripts/configure-frappe-sso.sh --apply --site test-frappe.proinspect.systems
    ```

    If the candidate image or installed set does not include `proinspect_connect`, abort before cutover and record E2/OB-06 as blocked; feature flags remain off and no shell is enabled. Never install an unreviewed app into the existing environment.

20. **Create local backups, verify manifests and rehearse the isolated PostgreSQL restore before any cutover.**

    ```bash
    bash scripts/backup.sh --local
    snapshot="$(find .local/backups -maxdepth 1 -type d -name 'snapshot-*' | sort | tail -n 1)"
    bash scripts/restore-check.sh --local "$snapshot"
    bash scripts/restore-drill.sh "$snapshot"
    ```

    For the independent encrypted copy, fill ignored `.local/backup.env` with private R2 restic/D1/document-copy settings, then:

    ```bash
    bash scripts/backup.sh --remote
    bash scripts/restore-check.sh
    ```

    Verify an independent copy and SQL/native restore evidence. Local dumps are plaintext; protect them with host disk encryption and private permissions. Not executed during the closeout.

21. **Connect the existing tunnel locally and perform hostname cutover only as a separately approved change.**

    ```bash
    bash scripts/start-tunnel.sh
    curl -fsS http://127.0.0.1:20241/ready && echo "tunnel-ready"
    bash scripts/monitor.sh --tunnel
    ```

    Follow [CUTOVER.md](../../infrastructure/runtime/networking/CUTOVER.md) per hostname: verify the internal origin and policy first, remove only that exact test hostname from the Worker domain list, let CI deploy, verify release, then create the proxied CNAME to the existing tunnel. Do not replace non-test DNS records or create another tunnel. This step was not executed and remains blocked by the unresolved canonical domain and explicit cutover authorization.

22. **Execute the authorized Frappe candidate cutover in the maintenance window only after all preceding gates pass.** Work from `infrastructure/runtime` in Bash; preserve the pre-change backup and old image. Stop if any gate fails; see [phase1-infrastructure-results.md](../implementation/phase1-infrastructure-results.md) for the full gate definitions.

    ```bash
    set -euo pipefail
    bash scripts/capacity.sh --require
    python3 scripts/frappe.py validate
    python3 scripts/frappe.py status
    python3 scripts/frappe.py inspect
    python3 scripts/frappe.py pull --apply
    python3 scripts/frappe.py shared --apply
    python3 scripts/frappe.py backup --apply
    python3 scripts/frappe.py upgrade --apply --recovery-tested
    python3 scripts/frappe.py health
    ```

    `--apply` is mandatory for mutation; `--recovery-tested` requires recorded restoration rehearsal evidence. Never run an unapproved migration outside the window.

23. **Verify post-cutover health and integration boundaries before reopening writes.**

    ```bash
    python3 scripts/frappe.py health
    bash scripts/smoke.sh
    bash scripts/monitor.sh --tunnel
    curl -fsS -H 'Host: test-frappe.proinspect.systems' \
      http://127.0.0.1:8081/api/method/ping && echo
    bash scripts/test-keycloak-integration.sh
    bash scripts/test-documenso-integration.sh
    ```

    Confirm Flow health and restart persistence, both queues, scheduler, socket clients, callback authentication, Terraform-free local health, tunnel readiness, and (only if those profiles and fixtures were authorized) Keycloak and Documenso checks. Verify external HTTPS only after a separately approved DNS cutover. Expect `{"message":"pong"}` from the local ping.

24. **Close the change or roll back safely.** If any gate in steps 11–23 fails, stop, preserve logs and backups privately, and use the rollback/recovery procedures in [phase1-infrastructure-results.md](../implementation/phase1-infrastructure-results.md): image-only rollback only between schema-compatible releases, or deliberate database restore with `--recovery-tested` and explicit confirmation. Never resolve a failure by deleting volumes, pruning images or reinitialising the site. On success, record the deployed digest, run IDs, backup restoration evidence, verification outputs and any remaining blockers in the registers, regenerate `docs/implementation/phase1-acceptance-report.md`, and update the closeout status honestly.

Records to update after any real execution: [ACCEPTANCE_EVIDENCE_REGISTER.md](../registers/ACCEPTANCE_EVIDENCE_REGISTER.md), [OPEN_BLOCKERS_REGISTER.md](../registers/OPEN_BLOCKERS_REGISTER.md), [ENVIRONMENT_REGISTER.md](../registers/ENVIRONMENT_REGISTER.md) and [ACCEPTANCE.md](../runtime/ACCEPTANCE.md).
