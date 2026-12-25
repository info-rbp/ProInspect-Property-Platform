# Phase 1 application expansion results

Status: **All 15 intended Frappe site applications (14 upstream plus ProInspect Connect; Flow supporting) built, installed, migrated, tested in scoped disposable CI, restored and published as an immutable candidate on 25 December. Protected acceptance, broader app-specific requirements and persistent runtime remain open.**

Evidence date: 2026-12-24 (UTC). Reconciled 2026-12-24 against `main` head `7525f89b21d2d7d1dc425cc3f21ce97819cc4c9e`.

No secrets, token values or customer data are recorded here.

## Historical 13-app combined candidate run

Combined remote ARM64 candidate run `51519890287` (workflow `Build ProInspect Frappe`, conclusion `success`).

| Item | Verified value |
| --- | --- |
| Run | `51519890287` (workflow `Build ProInspect Frappe`) |
| Head commit | `7525f89b21d2d7d1dc425cc3f21ce97819cc4c9e` |
| Job | `159220963080` (name: `Candidate ARM64 build and immutable commit publication`) |
| Immutable tag | `sha-7525f89b21d2d7d1dc425cc3f21ce97819cc4c9e` |
| Image digest | `sha256:6417bb4d4d2962cfb7274db867b3ee5fea444024c5cdb84e8a9286113e4ed70c` |
| Tested image (`TESTED_ID`) | `sha256:30e470ef13795aef287af0f8db1a0123597d74c1ffffd47d5f0446062136d44f` |
| Artifact | `17743698037` |
| Installed applications | 12 upstream applications plus ProInspect Connect (13 installed applications total); expanded applications Wiki, Payments, Learning, AU Localisation and Builder; AU Localisation patch `infrastructure/frappe/patches/fix_erpnext_australian_localisation_company_hooks.py`; Builder pin `duckdb==1.4.3` |

## Historical expanded acceptance matrix (superseded for current status)

Expanded acceptance matrix per instruction §32 for the expanded approved applications (Wiki, Payments, Learning, AU Localisation, Builder, Doc Intelligence, DocStudio). Source/publisher/licence/compatibility assessments exist for seven; historical shared dependency locks covered five; image build, clean site installation, migration, frontend assets, routes, permission checks, data isolation, functional smoke tests, API integration tested, existing regression tests, backup and restore, candidate publication and documentation completed are executed only for the five combined candidate applications; Doc Intelligence and DocStudio are `Not executed`.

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

## Local verification executed (2026-12-24)

All commands below were executed from the repository root on the development host. No Docker container, image, volume, network, database, site, Cloudflare resource or GitHub setting was changed by these checks.

| Command | Observed outcome |
| --- | --- |
| `python3 infrastructure/frappe/lock.py audit` | Passed (exit 0; all pinned source versions resolved) |
| `python3 infrastructure/frappe/test_phase1.py` | 13 tests, OK |
| `npm test` | 41 tests, 41 pass, 0 fail, 0 skipped |
| `python3 -m unittest discover -s services/frappe/proinspect_connect/tests -p 'test_*.py'` | 64 tests, OK, no Frappe site required |

## Historical scope and notes

- Doc Intelligence and DocStudio remain outside the combined candidate operational scope: image build, clean site installation, migration, frontend assets, routes, permission checks, data isolation, functional smoke tests, API integration tested, existing regression tests, backup and restore, candidate publication and documentation completed are `Not executed` for those two apps. Source and selected revision assessments do not establish shared lock or build acceptance.
- Licence review: Learning is `Blocked (AGPL legal review pending)` and AU Localisation is `Blocked (GPL legal review pending)`. These apps are recorded as `Blocked` for licence review; the combined candidate operational scope does not depend on them.
- Compatibility: AU Localisation is `Conditional (patch)` (upstream behaviour fixed by the idempotent patch `infrastructure/frappe/patches/fix_erpnext_australian_localisation_company_hooks.py`); Doc Intelligence is `Conditional (security patch)`; Builder is `Passed (static; duckdb 1.4.3)`.
- Persistent installation status is `Deferred` for all applications (see [OPEN_BLOCKERS_REGISTER.md](../registers/OPEN_BLOCKERS_REGISTER.md), OB-08).
- Live Stripe sandbox acceptance remains open (OB-24); live Australian compliance testing remains open (OB-26); Builder routing decision remains open (OB-27).
- Register-level records: [APPLICATION_ACCEPTANCE_REGISTER.md](../registers/APPLICATION_ACCEPTANCE_REGISTER.md), [ACCEPTANCE_EVIDENCE_REGISTER.md](../registers/ACCEPTANCE_EVIDENCE_REGISTER.md), [ENVIRONMENT_REGISTER.md](../registers/ENVIRONMENT_REGISTER.md), [OPEN_BLOCKERS_REGISTER.md](../registers/OPEN_BLOCKERS_REGISTER.md), [RELEASE_CONTROLS.md](../operations/RELEASE_CONTROLS.md).
- The final documentation-only reconciliation commit `604e1bc4a5f1e29a71ac42b65219d69273f31dfe` does not match the candidate workflow path filters (workflow file, `infrastructure/frappe/**`, `services/frappe/proinspect_connect/**`), so no new combined candidate run was triggered for it; the authoritative combined candidate evidence remains run `51519890287` (head `7525f89b21d2d7d1dc425cc3f21ce97819cc4c9e`).

### First evidence correction (25 December 2026)

Historical run `51519890287` establishes combined installation, migration, asset build, generic health and disposable restore for its 13-app inventory. It does not establish independent route, permission, data-isolation, functional, API or per-app restored-data acceptance for the five additions. The rows above are narrowed accordingly. The newly proposed DocStudio pin and Wiki tests are not evidence of a successful new image. See `docs/implementation/phase1-corrective-closeout.md` for pending verification.

## Current candidate and acceptance matrix

[Run 51741970723](https://github.com/info-rbp/ProInspect-Property-Platform/actions/runs/51741970723), job `159954738531`, source `f4054f1bfd6756128c3db4f6839ff41bc31ea534`, registry digest `sha256:53fcbd8a02411c176959fc68f3bb27491e9b980106dc2ddfd9dcae1b05e0d798`. All seven approved additions have reproducible pins and successful shared image build/installation/migration/assets/restore and publication. See the [current acceptance register](../registers/APPLICATION_ACCEPTANCE_REGISTER.md) for the revised matrix and the [corrective closeout](phase1-corrective-closeout.md) for actual targeted tests, final digest, and remaining gates. Do not treat the historical 13-app matrix above as current. Licence and persistent runtime gates remain.
