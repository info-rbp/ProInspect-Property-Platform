# Wiki readiness report

Scope: spec §12.7 classification. Each item is recorded separately. Wiki is **not** described as fully operational or persistently available.

Upstream: `frappe/wiki` v3.7.0, commit `4ddc7dc06fcc4585eb293f5d3a5932abe43ab35c`. Supported Frappe versions: v15–v16. Pinned in `infrastructure/frappe/sources.lock.json`, `apps.json` and `python.lock` (`wiki==3.7.0`).

| Item | Status | Evidence |
|---|---|---|
| Wiki source locked | **Verified** | `python3 infrastructure/frappe/lock.py audit` passes; commit is a 40-hex SHA |
| Wiki included in accepted candidate | **Not verified** | Candidate build not yet run for this lock (OB-22). Candidate `sha-efa21af42bc046364bca6107866f27cbb35bf2e0` is preserved and not promoted to `16-dev` (OB-08) |
| Wiki installed and tested in disposable CI | **Not verified** | Requires remote ARM64 build and disposable site install. Not run |
| Wiki document control tested | **Partially verified** | 43 offline Python tests pass (`services/frappe/proinspect_connect/tests`). Not exercised on a Frappe site |
| Wiki publication workflow tested | **Partially verified** | Offline tests cover transitions, separation of duties, locked content and supersession. Controller writes on a live site not tested |
| Wiki permissions tested | **Not verified** | Requires synthetic identities on a disposable site (spec §12.5) |
| Wiki backup and restore tested | **Not verified** | Not run |
| Persistent Wiki site available | **Blocked** | No authorised persistent Frappe runtime (OB-08, OB-11). Requires persistent MariaDB/PostgreSQL-backed site. Google Drive remains the accessible authoritative Source of Truth |
| Keycloak integration verified | **Blocked** | Keycloak runtime not started; end-to-end SSO outstanding (OB-04) |
| Approved specification retrieval operational | **Not implemented** | Retrieval API and scoped read-only service identities are not built (spec §12.6) |

## What was delivered

- Lock pins for Wiki (PR #16).
- `PI Controlled Document` DocType with status workflow, role-gated transitions, separation of duties, locked approved content, supersession and audit events.
- Roles `PI Document Author`, `PI Document Reviewer`, `PI Document Approver`, seeded on install and migrate.
- Operator guide: `docs/operations/WIKI_DOCUMENT_CONTROL.md`.

## Blockers

1. Frappe site install and migrate with the new DocType have not been run. No disposable site is available locally.
2. Remote candidate build for Wiki has not been triggered.
3. No persistent Frappe, Keycloak or Documenso runtime is available: OB-04 (Keycloak), OB-05 (Documenso), OB-08 (promotion/cutover), OB-11 (persistent backend routing). Candidate build and acceptance for the expanded set is OB-22.
4. Retrieval API (spec §12.6) is not implemented.

## Acceptance status

Wiki is **foundation-complete with offline evidence only**. It is not accepted for Phase 2 content migration. Phase 2 content migration requires a running persistent site and verified access controls.
