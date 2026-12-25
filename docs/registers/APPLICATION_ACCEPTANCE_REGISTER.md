# Application acceptance register

Acceptance matrix per instruction §32 for every approved application (existing baseline, new approved apps, local ProInspect Connect) and evaluation status. Status values are limited to **Passed**, **Failed**, **Blocked**, **Deferred**, **Not applicable**, **Not executed**. Evidence is appended as remote CI runs complete; final values are published in [phase1-application-expansion-results.md](../implementation/phase1-application-expansion-results.md).

Baseline record date: 2026-12-24 (register created in PR A; expanded acceptance rows updated by PR H/I and the combined expanded candidate run `51519890287`).

## Accepted baseline (historical candidate run `51368081182`, digest `sha256:2e9511aaefcba882118590bb29039d0427a679402805c97452e9f3e8ab6527f9`)

| Check | Frappe/ERPNext/HRMS/CRM/Telephony/Helpdesk/Insights/Flow/ProInspect Connect | Evidence |
| --- | --- | --- |
| Source verified | Passed | Historical baseline + `sources.lock.json`; `verified-build.json` immutable |
| Publisher verified | Passed | frappe org / local rep |
| Licence reviewed | Passed (obligations recorded pending legal) | [LICENSING_REGISTER.md](LICENSING_REGISTER.md) |
| Compatibility verified | Passed | Baseline run `51263508606`; candidate run `51368081182` |
| Dependency lock verified | Passed | `lock.py audit`; python.lock 269 pins |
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

## Expanded approved applications (combined candidate run `51519890287`)

Expanded approved applications in the combined candidate run `51519890287` (head `7525f89b21d2d7d1dc425cc3f21ce97819cc4c9e`, digest `sha256:6417bb4d4d2962cfb7274db867b3ee5fea444024c5cdb84e8a9286113e4ed70c`, job `159220963080`). Doc Intelligence and DocStudio remain outside the combined candidate operational scope; their source/publisher/licence/compatibility rows are unchanged.

| Check | Wiki | Payments | Learning | AU Localisation | Builder | Doc Intelligence | DocStudio |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Source verified | Passed | Passed | Passed | Passed | Passed | Passed | Passed |
| Publisher verified | Passed | Passed | Passed | Passed | Passed | Passed | Passed |
| Licence reviewed | Passed (MIT) | Passed (MIT) | Blocked (AGPL legal review pending) | Blocked (GPL legal review pending) | Passed (MIT) | Passed (MIT) | Passed (MIT) |
| Compatibility verified | Passed (static) | Passed (static) | Passed (static) | Conditional (patch) | Passed (static; duckdb 1.4.3) | Conditional (security patch) | Passed (static) |
| Dependency lock verified | Passed (`lock.py audit`) | Passed (`lock.py audit`) | Passed (`lock.py audit`) | Passed (`lock.py audit`) | Passed (`lock.py audit`) | Not executed (selected revision only) | Not executed in historical run; newly pinned for next candidate |
| Image build passed | Passed (run `51519890287`) | Passed (run `51519890287`) | Passed (run `51519890287`) | Passed (run `51519890287`) | Passed (run `51519890287`) | Not executed | Not executed |
| Clean site installation passed | Passed (run `51519890287`) | Passed (run `51519890287`) | Passed (run `51519890287`) | Passed (run `51519890287`) | Passed (run `51519890287`) | Not executed | Not executed |
| Migration passed | Passed (run `51519890287`) | Passed (run `51519890287`) | Passed (run `51519890287`) | Passed (run `51519890287`) | Passed (run `51519890287`) | Not executed | Not executed |
| Frontend assets passed | Passed (run `51519890287`) | Passed (run `51519890287`) | Passed (run `51519890287`) | Passed (run `51519890287`) | Passed (run `51519890287`) | Not executed | Not executed |
| Routes passed | Not executed (app-specific evidence pending) | Not executed (app-specific evidence pending) | Not executed (app-specific evidence pending) | Not executed (app-specific evidence pending) | Not executed (app-specific evidence pending) | Not executed | Not executed |
| Permission checks passed | Not executed (app-specific evidence pending) | Not executed (app-specific evidence pending) | Not executed (app-specific evidence pending) | Not executed (app-specific evidence pending) | Not executed (app-specific evidence pending) | Not executed | Not executed |
| Data isolation passed | Not executed (app-specific evidence pending) | Not executed (app-specific evidence pending) | Not executed (app-specific evidence pending) | Not executed (app-specific evidence pending) | Not executed (app-specific evidence pending) | Not executed | Not executed |
| Functional smoke tests passed | Not executed (app-specific evidence pending) | Not executed (app-specific evidence pending) | Not executed (app-specific evidence pending) | Not executed (app-specific evidence pending) | Not executed (app-specific evidence pending) | Not executed | Not executed |
| API integration tested | Not executed (app-specific evidence pending) | Not executed (app-specific evidence pending) | Not executed (app-specific evidence pending) | Not executed (app-specific evidence pending) | Not executed (app-specific evidence pending) | Not executed | Not executed |
| Existing regression tests passed | Passed (run `51519890287`; phase1 13 tests, npm 41, proinspect_connect 64) | Passed (run `51519890287`; phase1 13 tests, npm 41, proinspect_connect 64) | Passed (run `51519890287`; phase1 13 tests, npm 41, proinspect_connect 64) | Passed (run `51519890287`; phase1 13 tests, npm 41, proinspect_connect 64) | Passed (run `51519890287`; phase1 13 tests, npm 41, proinspect_connect 64) | Not executed | Not executed |
| Backup and restore passed | Not executed (app-specific evidence pending) | Not executed (app-specific evidence pending) | Not executed (app-specific evidence pending) | Not executed (app-specific evidence pending) | Not executed (app-specific evidence pending) | Not executed | Not executed |
| Candidate publication verified | Passed (run `51519890287`) | Passed (run `51519890287`) | Passed (run `51519890287`) | Passed (run `51519890287`) | Passed (run `51519890287`) | Not executed | Not executed |
| Persistent installation status | Deferred | Deferred | Deferred | Deferred | Deferred | Deferred | Deferred |
| Documentation completed | Passed (phase1-application-expansion-results.md) | Passed (phase1-application-expansion-results.md) | Passed (phase1-application-expansion-results.md) | Passed (phase1-application-expansion-results.md) | Passed (phase1-application-expansion-results.md) | Not executed | Not executed |

## Evaluation applications

| Check | PropMS | Frappoint | Frappe Appointment | Frappe Suite |
| --- | --- | --- | --- | --- |
| Source/publisher verified | Passed | Passed | Passed | Passed |
| Licence reviewed | Failed (conflicting metadata) | Passed observation; legal pending | Passed observation; legal pending | Passed observation; legal pending |
| Isolated evaluation | Not executed | Not executed | Not executed | Not executed |
| Accepted shared runtime inclusion | Not applicable (excluded from shared manifest) | Not applicable | Not applicable | Not applicable |
| Owner decision | Deferred | Deferred | Deferred | Deferred |

### Evidence correction (25 December 2026)

Historical run `51519890287` establishes combined installation, migration, asset build, generic health and disposable restore for its 13-app inventory. It does not establish independent route, permission, data-isolation, functional, API or per-app restored-data acceptance for the five additions. The rows above are narrowed accordingly. The newly proposed DocStudio pin and Wiki tests are not evidence of a successful new image. See `docs/implementation/phase1-corrective-closeout.md` for pending verification.
