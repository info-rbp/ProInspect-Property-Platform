# Application acceptance register

Acceptance matrix per instruction §32 for every approved application (existing baseline, new approved apps, local ProInspect Connect) and evaluation status. Status values are limited to **Passed**, **Failed**, **Blocked**, **Deferred**, **Not applicable**, **Not executed**. Evidence is appended as remote CI runs complete; final values are published in [phase1-application-expansion-results.md](../implementation/phase1-application-expansion-results.md).

Baseline record date: 2026-12-24 (register created in PR A; expanded acceptance rows updated by PR H/I).

## Accepted baseline (historical candidate run `51368081182`, digest `sha256:2e9511aaefcba882118590bb29039d0427a679402805c97452e9f3e8ab6527f9`)

| Check | Frappe/ERPNext/HRMS/CRM/Telephony/Helpdesk/Insights/Flow/ProInspect Connect | Evidence |
| --- | --- | --- |
| Source verified | Passed | Historical baseline + `sources.lock.json`; `verified-build.json` immutable |
| Publisher verified | Passed | frappe org / local rep |
| Licence reviewed | Passed (obligations recorded pending legal) | [LICENSING_REGISTER.md](LICENSING_REGISTER.md) |
| Compatibility verified | Passed | Baseline run `51263508606`; candidate run `51368081182` |
| Dependency lock verified | Passed | `lock.py audit`; python.lock 223 baseline pins |
| Image build passed | Passed | Historical run `51263508606`; candidate run `51368081182` |
| Clean site installation passed | Passed | Run `51368081182` disposable site (all apps + proinspect_connect) |
| Migration passed | Passed | Run `51368081182` |
| Frontend assets passed | Passed | Run `51368081182` |
| Routes passed | Passed | `/desk`, `/hrms`, `/crm`, `/helpdesk`, `/insights` checked in candidate CI |
| Permission checks passed | Passed | ProInspect Connect technical endpoints fail-closed; webhook verification tested |
| Data isolation passed | Passed (technical foundation scope) | Offline contract/adapter tests |
| Functional smoke tests passed | Passed | Flow workers/scheduler/socket/callback/Redis event/jobs; Helpdesk defaults; ProInspect Connect records |
| API integration tested | Passed (technical) | Flow callback auth, webhook v1/v2 adapters |
| Existing regression tests passed | Passed | Run `51368081182`; `test_phase1.py` 8 tests |
| Backup and restore passed | Passed (disposable CI) | Run `51368081182` backup + restore schema/records |
| Candidate publication verified | Passed | `ghcr.io/info-rbp/proinspect-frappe:sha-efa21af42bc046364bca6107866f27cbb35bf2e0` digest `2e9511…7f9` |
| Persistent installation status | Blocked | No authorised persistent runtime; OB-08/OB-11 |
| Documentation completed | Passed | Phase 1 records |

## Expanded approved applications (pending Batch 1 / combined candidate runs)

| Check | Wiki | Payments | Learning | AU Localisation | Builder | Doc Intelligence | DocStudio |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Source verified | Passed | Passed | Passed | Passed | Passed | Passed | Passed |
| Publisher verified | Passed | Passed | Passed | Passed | Passed | Passed | Passed |
| Licence reviewed | Passed (MIT) | Passed (MIT) | Blocked (AGPL legal review pending) | Blocked (GPL legal review pending) | Passed (MIT) | Passed (MIT) | Passed (MIT) |
| Compatibility verified | Passed (static) | Passed (static) | Passed (static) | Conditional (patch) | Passed (static; duckdb 1.4.3) | Conditional (security patch) | Passed (static) |
| Dependency lock verified | Passed (`lock.py audit`, PR #16) | Not executed | Not executed | Not executed | Not executed | Not executed | Not executed |
| Image build passed | Not executed | Not executed | Not executed | Not executed | Not executed | Not executed | Not executed |
| Clean site installation passed | Not executed | Not executed | Not executed | Not executed | Not executed | Not executed | Not executed |
| Migration passed | Not executed | Not executed | Not executed | Not executed | Not executed | Not executed | Not executed |
| Frontend assets passed | Not executed | Not executed | Not executed | Not executed | Not executed | Not executed | Not executed |
| Routes passed | Not executed | Not executed | Not executed | Not executed | Not executed | Not executed | Not executed |
| Permission checks passed | Not executed | Not executed | Not executed | Not executed | Not executed | Not executed | Not executed |
| Data isolation passed | Not executed | Not executed | Not executed | Not executed | Not executed | Not executed | Not executed |
| Functional smoke tests passed | Not executed | Not executed | Not executed | Not executed | Not executed | Not executed | Not executed |
| API integration tested | Not executed | Not executed | Not executed | Not executed | Not executed | Not executed | Not executed |
| Existing regression tests passed | Not executed | Not executed | Not executed | Not executed | Not executed | Not executed | Not executed |
| Backup and restore passed | Not executed | Not executed | Not executed | Not executed | Not executed | Not executed | Not executed |
| Candidate publication verified | Not executed | Not executed | Not executed | Not executed | Not executed | Not executed | Not executed |
| Persistent installation status | Deferred | Deferred | Deferred | Deferred | Deferred | Deferred | Deferred |
| Documentation completed | Not executed | Not executed | Not executed | Not executed | Not executed | Not executed | Not executed |

## Evaluation applications

| Check | PropMS | Frappoint | Frappe Appointment | Frappe Suite |
| --- | --- | --- | --- | --- |
| Source/publisher verified | Passed | Passed | Passed | Passed |
| Licence reviewed | Failed (conflicting metadata) | Passed observation; legal pending | Passed observation; legal pending | Passed observation; legal pending |
| Isolated evaluation | Not executed | Not executed | Not executed | Not executed |
| Accepted shared runtime inclusion | Not applicable (excluded from shared manifest) | Not applicable | Not applicable | Not applicable |
| Owner decision | Deferred | Deferred | Deferred | Deferred |
