# Change and incident management

Status: lightweight Phase 1 development controls; no live incident or maintenance window was processed in this closeout.

## Change classes

| Class | Examples | Required controls |
| --- | --- | --- |
| Local candidate change | Configuration, scripts, docs, tests on a branch | Small tested working set, static/unit checks, `git diff --check`, secret review, no destructive commands |
| Shared runtime change | Pin update, Compose change, base service restart | Capacity gate, Compose validation, snapshot/backup, written owner authorisation, verify health, record evidence |
| Frappe image/site change | Candidate build, digest acceptance, promotion, site migration | Protected release channels, ARM64 acceptance with disposable site, `frappe.py` gate flags (`--apply`, `--recovery-tested`), maintenance window, backup and rollback plan |
| Identity/signing change | Keycloak realm/client/provider, Documenso certificate/admin/webhook | Explicit `--apply`, synthetic fixtures, private secret handling, least privilege, no real customer data, separate approval for real certificates/domains |
| Edge/DNS change | Cloudflare Worker deploy, tunnel CNAME cutover, domain declaration | Resolve canonical domain discrepancy, verify origin internally, owner approval, only remove exact test hostname from Worker, verify release/HTTPS, no non-test DNS mutation |
| Emergency rollback | Image-only rollback, database restore | Preserve logs/backups, verify schema compatibility before image rollback, deliberate restore with confirmation and recovery evidence, never delete volumes |

Direct commits to `main` are authorised by the owner; pull requests are optional. Do not commit secrets, private configs, customer data, backup artifacts, certificates or private requirement contents.

## Incident response (development environment)

1. Stop further mutations and preserve private diagnostics/logs; do not expose credentials or private URLs.
2. Classify: credential exposure, data loss, destructive container/volume event, service failure, release-control breach, or blocked capacity.
3. Contain: revoke/rotate exposed credentials immediately; isolate affected containers; disable any affected feature flag (all feature flags are off by default).
4. Recover using verified backups/native restores in isolated disposable targets first where possible; never overwrite live data as a test.
5. Verify health, record timeline, root cause, corrected controls and evidence in the registers; update closeout/acceptance status honestly.
6. Report security vulnerabilities privately to the repository owner; do not post exploit details in public issues.

Never claim provisioning, installation or deployment without verification. If a command was not run, mark it blocked or not executed.
