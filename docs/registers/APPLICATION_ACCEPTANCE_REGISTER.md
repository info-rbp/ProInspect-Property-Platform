# Application acceptance register

**Revised owner scope (2026-12-25):** [owner decisions](../implementation/phase1-owner-revised-scope.md). All four previously evaluated apps approved for installation/use. Comprehensive application-specific functionality, provider and end-to-end tests are deferred to the dedicated final application testing stage; prior CI evidence remains valid and existing required guards remain. Unexecuted tests are not passes. Persistent hosting is deferred.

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

## Expanded approved applications — historical 15-app scoped evidence

[Run 51741970723](https://github.com/info-rbp/ProInspect-Property-Platform/actions/runs/51741970723), job `159954738531`, source `f4054f1bfd6756128c3db4f6839ff41bc31ea534`, registry digest `sha256:53fcbd8a02411c176959fc68f3bb27491e9b980106dc2ddfd9dcae1b05e0d798`. Historical 13-app candidate remains preserved; see [expansion results](../implementation/phase1-application-expansion-results.md). Shared build and install checks are not app-specific functional acceptance. In mixed cells, Passed applies only to the named scenario; all unexecuted scenarios remain open.

| Check | Wiki | Payments | Learning | AU Localisation | Builder | Doc Intelligence | DocStudio |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Source / publisher verified | Passed (recorded source metadata) | Passed (recorded source metadata) | Passed (recorded source metadata) | Passed (recorded source metadata) | Passed (recorded source metadata) | Passed (recorded source metadata) | Passed (recorded source metadata) |
| Licence obligations | Owner accepted | Owner accepted | Owner accepted | Owner accepted | Owner accepted | Owner accepted | Owner accepted |
| Dependency lock, ARM64 build, clean install, repeat install, migration, assets | Passed (shared candidate) | Passed (shared candidate) | Passed (shared candidate) | Passed (shared candidate) | Passed (shared candidate) | Passed (shared candidate) | Passed (shared candidate) |
| Routes | Not executed (independent app routes) | Not executed (independent app routes) | Not executed (independent app routes) | Not executed (independent app routes) | Not executed (independent app routes) | Not executed (independent app routes) | Not executed (independent app routes) |
| Permission checks | Passed (scoped retrieval/denial) | Not executed | Not executed (broader roles) | Not executed | Not executed | Passed (owner-only/deny writes) | Passed (save/permissions module) |
| Data isolation | Passed (scoped snapshot reads) | Not executed | Not executed (broader isolation) | Not executed | Not executed | Passed (owner-only list/detail/count) | Passed (selected negative permission tests) |
| Functional smoke tests | Passed (approved content snapshot) | Passed (Stripe Settings test) | Passed (lesson locking) | Passed (repeat hooks, no mutation) | Passed (render and publish/unpublish) | Passed (quarantine only; processing blocked) | Passed (DOCX export/save/permissions) |
| API integration | Passed (read-only synthetic specification API) | Not executed (Stripe sandbox) | Not executed | Not executed | Not executed | Passed (provider calls denied) | Not executed (signing integration) |
| Existing regression tests | Passed (shared foundation and named tests) | Passed (shared foundation and named tests) | Passed (shared foundation and named tests) | Passed (shared foundation and named tests) | Passed (shared foundation and named tests) | Passed (shared foundation and named tests) | Passed (shared foundation and named tests) |
| Backup and restore | Passed (shared restore + approved snapshot checksum) | Passed (shared schema; per-app records unverified) | Passed (shared schema; per-app records unverified) | Passed (shared schema; per-app records unverified) | Passed (shared schema; per-app records unverified) | Passed (shared schema; per-app records unverified) | Passed (shared schema; per-app records unverified) |
| Candidate publication | Passed (immutable tag; protected acceptance pending) | Passed (immutable tag; protected acceptance pending) | Passed (immutable tag; protected acceptance pending) | Passed (immutable tag; protected acceptance pending) | Passed (immutable tag; protected acceptance pending) | Passed (immutable tag; protected acceptance pending) | Passed (immutable tag; protected acceptance pending) |
| Persistent installation | Deferred | Deferred | Deferred | Deferred | Deferred | Deferred | Deferred |
| Documentation | Passed (scoped evidence) | Passed (scoped evidence) | Passed (scoped evidence) | Passed (scoped evidence) | Passed (scoped evidence) | Passed (scoped evidence) | Passed (scoped evidence) |

No full application-specific acceptance is implied; the detailed [corrective closeout](../implementation/phase1-corrective-closeout.md) maps actual test markers and remaining coverage. OB-22 installation scope is now closed by the revised 18-app candidate; broader testing is deferred.

## Evaluation applications

| Check | PropMS | Frappoint | Frappe Appointment | Frappe Suite |
| --- | --- | --- | --- | --- |
| Source/publisher verified | Passed | Passed | Passed | Passed |
| Licence reviewed | Owner accepted observed conflict | Owner accepted | Owner accepted | Owner accepted |
| Isolated evaluation | Not executed (earlier source-only; owner now approves installation) | Passed (isolated install, restore and selected booking tests; broader tests pending) | Passed (isolated install, restore and selected availability/permission/leave tests; broader tests pending) | Historical source-only; later independent install passed |
| Revised runtime inclusion | Passed (combined disposable install) | Passed (combined disposable install) | Passed (combined disposable install) | Passed (independent disposable install/migrate) |
| Owner decision | Approved for installation/use | Approved for installation/use | Approved for installation/use | Approved for independent infrastructure/use |

### Historical evidence correction (25 December 2026)

Historical run `51519890287` establishes combined installation, migration, asset build, generic health and disposable restore for its 13-app inventory. It does not establish independent route, permission, data-isolation, functional, API or per-app restored-data acceptance for the five additions. The rows above are narrowed accordingly. The corrected 15-app candidate has now passed the specific scenarios above. No broader acceptance is inferred.

## Revised installation evidence

[51756719350](https://github.com/info-rbp/ProInspect-Property-Platform/actions/runs/51756719350): 18 shared applications verified, installed, migrated, backup/restored and immutable publication passed. [51762978722](https://github.com/info-rbp/ProInspect-Property-Platform/actions/runs/51762978722): independent Suite and Mailroom install/migration and media build checks passed. See [revised installation closeout](../implementation/phase1-revised-installation-closeout.md). App-specific comprehensive testing, production security acceptance and persistent deployment remain deferred; no new broad functional pass is claimed.
