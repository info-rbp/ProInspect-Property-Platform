# Wiki readiness report

Scope: spec §12.7 classification. Each item is recorded separately. Wiki is **not** described as fully operational or persistently available.

Upstream: `frappe/wiki` v3.7.0, commit `4ddc7dc06fcc4585eb293f5d3a5932abe43ab35c`. Supported Frappe versions: v15–v16. Pinned in `infrastructure/frappe/sources.lock.json`, `apps.json` and `python.lock` (`wiki==3.7.0`).

| Item | Status | Evidence |
|---|---|---|
| Wiki source locked | **Verified** | `python3 infrastructure/frappe/lock.py audit` passes; commit is a 40-hex SHA |
| Wiki included in published candidate | **Installed in candidate** | Run `51741970723`, digest `53fcbd8a…d798`; not protected-accepted or promoted (OB-08) |
| Wiki installed and tested in disposable CI | **Installation and selected scenarios verified** | Run `51741970723`, install/migrate/restore and targeted Wiki spec test. |
| Wiki document control tested | **Verified for targeted disposable scenario** | SPECIFICATION_ACCEPTANCE; 68 Connect offline tests and real synthetic site roles |
| Wiki publication workflow tested | **Verified for scoped synthetic publication** | Approved snapshot and retrieval on disposable site; owner policy and persistent workflow remain open |
| Wiki permissions tested | **Partially verified** | Scoped retrieval, negative access and default off passed; broader Wiki routes/search/attachments unverified |
| Wiki backup and restore tested | **Verified in disposable CI** | Site restore and approved snapshot checksum equality passed |
| Persistent Wiki site available | **Blocked** | No authorised persistent Frappe runtime (OB-08, OB-11). Requires persistent MariaDB/PostgreSQL-backed site. Google Drive remains the accessible authoritative Source of Truth |
| Keycloak integration verified | **Blocked** | Keycloak runtime not started; end-to-end SSO outstanding (OB-04) |
| Approved specification retrieval operational | **Targeted disposable acceptance passed** | Frozen checksum-addressed snapshot and scoped specification API default off; no persistent site or actual service identity provisioned. |

## What was delivered

- Lock pins for Wiki (PR #16).
- `PI Controlled Document` DocType with status workflow, role-gated transitions, separation of duties, locked approved content, supersession and audit events.
- Roles `PI Document Author`, `PI Document Reviewer`, `PI Document Approver`, seeded on install and migrate.
- Operator guide: `docs/operations/WIKI_DOCUMENT_CONTROL.md`.

## Remaining blockers

- [Run 51741970723](https://github.com/info-rbp/ProInspect-Property-Platform/actions/runs/51741970723), job `159954738531`, source `f4054f1bfd6756128c3db4f6839ff41bc31ea534`, registry digest `sha256:53fcbd8a02411c176959fc68f3bb27491e9b980106dc2ddfd9dcae1b05e0d798`. Selected controls passed; persistent Frappe and SSO, actual users, broader Wiki access/retrieval surfaces, operational backup/monitoring and owner approval remain unverified.
- Resolve single-owner document approval policy and reconcile SOT-001 etc. with controlled-document identifiers before content migration. Do not weaken separation of duties without an explicit owner decision.
- Keep Google Drive authoritative until a private persistent Wiki has verified access, actual backup/restore, and migration approval.

Wiki is **technically ready for the next controlled hosting and governance stage**, not accepted for production or Phase 2 content migration.
