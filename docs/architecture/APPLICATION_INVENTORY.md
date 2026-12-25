# Application inventory

Unit-level inventory for the expanded Phase 1 ecosystem. Canonical lifecycle decisions and evidence are in the [Application Decision Register](../registers/APPLICATION_DECISION_REGISTER.md); upstream metadata is in the [Upstream Source and Version Register](../registers/UPSTREAM_SOURCE_VERSION_REGISTER.md). This inventory records what was discovered in the selected upstream revisions, not approved business requirements.

## Existing baseline (preserved)

| App | Installed identifier | Version / commit | DocTypes inspected | Integration role | Owner of record category |
| --- | --- | --- | --- | --- | --- |
| Frappe | `frappe` | 16.68.0 / `1e59ebb` | Framework core | Runtime, auth boundary, Desk, REST API | Users, roles, sessions, framework metadata |
| ERPNext | `erpnext` | 16.64.0 / `d227589` | ERPNext modules | Accounting authority | Company, chart of accounts, invoices, payments, ledgers |
| HRMS | `hrms` | 16.61.0 / `89e50d1` | HR/leave modules | HR/leave foundation | Employee, leave records |
| CRM | `crm` | 16.10.0 / `3f710ff` | CRM modules | CRM foundation | Leads/deals/contacts (when activated) |
| Telephony | `telephony` | 0.0.1 / `ce3eed5` | Telephony | Helpdesk dependency | Telephony configuration/logs |
| Helpdesk | `helpdesk` | 16.3.0 / `937f42f` | Helpdesk modules | Support desk | Tickets, SLAs, knowledge articles |
| Insights | `insights` | 3.52.2 / `92b117a` | Insights | Analytics/reporting | Query/report definitions (not business master data) |
| Flow (`frappe-flow`) | Package 0.1.31 from Frappe harness | Same as frappe | Flow daemon | Event/agent run foundation | Flow runtime state/events |
| ProInspect Connect | `proinspect_connect` | Local app 0.1.0 → expanded in this work | 4 existing technical DocTypes + expansion DocTypes | Shared technical integration boundary | Controlled document metadata, audit, idempotency, webhook/payment/learning technical mappings (not ERPNext financial records) |

## Approved application expansion (selected revisions)

| App | Installed identifier | Selected revision | DocTypes / surfaces inspected | Dependencies | Lifecycle status at register creation |
| --- | --- | --- | --- | --- | --- |
| Frappe Wiki | `wiki` | v3.7.0 `4ddc7dc` | 21 DocTypes incl. Wiki Space, Wiki Document, Wiki Page, Wiki Change Request, Wiki Revision; permissions/system hooks; routes `/wiki-app`; guest/feedback & REST surfaces | frappe | Approved; dependency locking/implementation in progress |
| Frappe Payments | `payments` | v16.0.2 `b51f7a9` | 10 gateway settings DocTypes; `Stripe Settings`; web-form override; guest checkout endpoints; scheduler | frappe | Approved; locking/implementation in progress |
| Frappe Learning | `lms` | v16.8.0 `85fd526` | 72 DocTypes incl. LMS Course, Course Chapter, Course Lesson, LMS Enrollment, LMS Certificate, quizzes/assignments; hooks `app_name=frappe_lms`; `/lms` routes; guest catalogue endpoints | frappe, payments | Approved; locking/implementation in progress |
| ERPNext Australian Localisation | `erpnext_australian_localisation` | v16.3.4 `fe3c72b` | 16 DocTypes incl. AU Tax Code/Determination, BAS report/labels/periods, Payment Batch + ABA generator, bank statement formats; patches/custom fields; monthly scheduler; Company hooks | erpnext | Approved; compatibility patch required |
| Frappe Builder | `builder` | v1.40.1 `1ecc0a5` | 19 DocTypes incl. Builder Page, Component, Settings, Client Script, Snapshot, AI provider/session; website generator; assets; scheduler analytics | frappe | Approved; locking/implementation in progress |
| Doc Intelligence | `doc_intelligence` | main `7cbdee5` (v1.0.0) | 4 DocTypes: AI Document, DI Provider Log, DI Copilot Log, Doc Intelligence Settings; SPA assets; scheduled stuck-document sweep | frappe (ERPNext optional) | Approved conditional on security hardening; provider processing disabled |
| DocStudio | `docstudio` | v1.0.1 `cae9c6a` | 9 DocTypes incl. Template, Theme, Field Mapping, Terms Block, Document Version, Settings, Excluded DocType, Role; preview/DOCX API; no scheduler/outbound | frappe | Approved; locking/implementation in progress |

## Previously evaluated applications — owner-approved 25 December 2026

The owner approved all four for installation and use. The historical source findings remain; use independent runtimes where dependencies or hooks conflict. [Revised scope](../implementation/phase1-owner-revised-scope.md). Do not treat approval as installation evidence.

| App | Installed identifier | Selected revision | DocTypes inspected | Declared dependencies | Compatibility and scope |
| --- | --- | --- | --- | --- | --- |
| PropMS | `propms` | `e5200c70` (v16.50.3) | 48 DocTypes: property, building/unit, lease, lease schedule/increment, rent invoice, maintenance/issue, meter reading, key/key set, daily checklist, guard shift, visitor/door, utilities, reports; modules for property, accounting hooks, maintenance; custom fields via hooks | frappe, erpnext (pyproject) | Licence discrepancy accepted by owner; verify technical installation compatibility |
| Frappoint | `frappoint` | `13fb43ad` (`version-16`, `__version__` 0.0.1) | 34 DocTypes incl. Service Provider, Service Provider Service/Shift/Slot, Service Appointment, Service Booking/Item, Payment Reference, Guest, Lost Reason, Availability Counter; website routes `/frappoint`, `/portal`, `/booking_desk`; payment/HRMS/ERPNext integration | frappe, erpnext, hrms, payments | Owner approved app; booking workflow definition Phase 2 |
| Frappe Appointment | `frappe_appointment` | v1.3.5 `20b8a2a` | 7 DocTypes: Appointment Group, Settings, Slot Duration, Time Slot, Event Doctype Link, Members, User Appointment Availability; overrides Event/Google Calendar/Leave Application; routes `/schedule`; guest API | frappe; optional ERPNext/HRMS/CRM/Google/Zoom | Owner approved app; meeting/booking boundary Phase 2, avoid competing hooks |
| Frappe Suite | `suite` | `develop` `ed8b1a7` (v0.1.0) | 95 DocTypes across Drive, Writer, Sheets, Slides, Meet, Mail, Calendar, Contacts; 7 products; submodules `frappe-ui`, `flock`; many guest routes; external Mailroom/SFU/recorder/collab servers | frappe (>=16.62,<18); 17+ direct Python deps; external services | Owner approved separate Suite infrastructure; dependency conflict with approved stack; alpha maturity |

## Excluded inventory

| Application | Status | Notes |
| --- | --- | --- |
| Raven | Excluded | Must not be added to manifests or images. |
| Group D deferred applications | Excluded/deferred | No approved identifiers exist in this repository; do not install without explicit owner decision. |

## Asset and dependency summary

- Approved new Python distributions added for the combined candidate include: `stripe`, `braintree`, `razorpay`, `paytmchecksum`, `pycryptodome`, `gocardless-pro`, `setuptools`, `websocket-client`, `cairocffi`, `fuzzywuzzy`, `jsmin`, `csscompressor`, `litellm`, `json-repair`, `openai`, `anthropic` plus transitive pins resolved with `uv` against the existing 223-pin lock (Builder downgrades DuckDB 1.4.5 → 1.4.3, satisfying Frappe/Insights `~=1.4.3` and Builder `==1.4.3`); the final lock contains 269 pins including the AU Localisation and Builder app constraints.
- JS/frontend builds for Wiki, Learning, Builder, Frappoint and Appointment require Node tooling in the remote build image; the approved candidate build uses existing Frappe `bench build --app` for every locked app with a `package.json`. Asset build outcomes are recorded in the final application expansion report.
- No additional system packages are introduced for the approved set unless the remote build proves a missing runtime (LMS declares `libxml2-dev`/`libxslt1-dev`; Cairo runtime for `cairocffi` is checked during acceptance). Previously evaluated apps are now owner-approved for installation; only publish verified immutable candidates and retain protected promotion. Suite uses separate dependency/runtime boundary.
