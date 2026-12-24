# Upstream source and version register

Source verification record for approved and evaluated applications per instruction §10. Facts were verified 2026-12-24 from public GitHub API metadata, repository files at the selected immutable commit, and Marketplace references; Marketplace compatibility statements are not treated as demonstrated runtime compatibility. No repository URL, tag, identifier or SHA is invented.

## Existing accepted baseline (retained)

| App | Canonical repository | Publisher | Licence | Selected ref / version / SHA | Declared framework / Python | Notes |
| --- | --- | --- | --- | --- | --- | --- |
| frappe | https://github.com/frappe/frappe | Frappe Technologies | MIT | `v16.68.0` / 16.68.0 / `1e59ebb8121933131de8bea83d58e8e6c80ac43b` | v16 / >=3.14,<3.15 | Existing baseline; Flow 0.1.31 from same commit; no change |
| erpnext | https://github.com/frappe/erpnext | Frappe Technologies | GPL-3.0 | `v16.64.0` / 16.64.0 / `d22758970c61af330a666f1e2720eb8ed78750c4` | v16 / >=3.14,<3.15 | Existing baseline; accounting authority |
| hrms | https://github.com/frappe/hrms | Frappe Technologies | GPL-3.0 | `v16.61.0` / 16.61.0 / `89e50d1d9ab6c6e9cc843f38d47b910baf6e88ba` | v16 / >=3.14,<3.15 | Existing baseline |
| crm | https://github.com/frappe/crm | Frappe Technologies | AGPL-3.0 | `v16.10.0` / 16.10.0 / `3f710ff8f656032a52e9ba7a582d760d78df0d2a` | v16 / >=3.14,<3.15 | Existing baseline |
| telephony | https://github.com/frappe/telephony | Frappe Technologies | AGPL-3.0 | `develop` pinned / 0.0.1 / `ce3eed5283b4145c4d9fd9e79f3fc24aff0a5896` | v16 / >=3.14,<3.15 | Existing baseline |
| helpdesk | https://github.com/frappe/helpdesk | Frappe Technologies | AGPL-3.0 | `v16.3.0` / 16.3.0 / `937f42f453c59e0ab4267360a50b687f6d5b3f45` | v16 / >=3.14,<3.15 | Existing baseline; two compatibility patches retained |
| insights | https://github.com/frappe/insights | Frappe Technologies | AGPL-3.0 | `v3.52.2` / 3.52.2 / `92b117a039cf0fbb075f3c39661140f4d83474dc` | v16 / >=3.14,<3.15 | Existing baseline |

## Approved applications

### Frappe Wiki (highest priority)

- **Canonical repository / publisher:** https://github.com/frappe/wiki — Frappe Technologies Pvt Ltd (`app_publisher = "Frappe"`).
- **Marketplace:** https://cloud.frappe.io/marketplace/apps/wiki.
- **Licence:** MIT (LICENSE, hooks `app_license = "MIT"`).
- **Selected revision:** tag `v3.7.0`, version 3.7.0, SHA `4ddc7dc06fcc4585eb293f5d3a5932abe43ab35c` (commit date 2026-12-08); latest tag inspected; `develop` head `1c78bfb` newer but unstable — stable tag selected.
- **Metadata:** pyproject name `wiki`, Python `>=3.10`; deps `markdown-it-py>=3.0`, `mdit-py-plugins>=0.4`, `duckdb>=1.4.3,<2`, `nh3~=0.3.7` (all already satisfied by existing lock pins). Node app assets: package.json (tailwind, satori, resvg), frontend build. No extra system package declared.
- **Frappe requirements:** `frappe`; hooks `required_apps` not set.
- **Identifier:** `wiki`.
- **Install/migration hooks:** `after_install = wiki.install.after_install`; patches exist; scheduler jobs (webhook/log cleanup etc.), telemetry/git sync optional endpoints.
- **Custom DocTypes/fields:** 21 DocTypes including Wiki Space, Wiki Document, Wiki Page, Wiki Revision, Wiki Change Request, Wiki Content Blob, Wiki Space Role, Wiki Settings, Wiki GitHub Connection/Webhook Log, Wiki Git Sync Log, Wiki Feedback. Native permission hooks `wiki.permissions.wiki_space_*`, `wiki_document_*`, `wiki_cr_*`; `permission_query_conditions` apply to spaces, documents and change requests (Wiki Page permissions only System Manager/Wiki Approver).
- **Permission behaviour / guest access:** private-by-default target requires explicit configuration review; upstream contains legacy `allow_guest` support on Wiki Page, migrated pages historically set `allow_guest=1`, and guest-facing feedback/GitHub webhook routes exist. The Phase 1 controlled foundation must keep Internal Source of Truth private (see Wiki readiness/report), use synthetic users, and not treat upstream defaults as approval for guest exposure. Search indexing/revision/attachment restrictions must be tested.
- **Outbound connections:** GitHub sync API, broken-link report checks, telemetry; all non-essential for controlled publication and must remain disabled/unconfigured. No external calls at import.
- **Security review:** no known critical RCE observed; controls to verify in disposable CI: anonymous access, cross-role isolation, search/attachment/revision isolation, publication permissions. Upstream core files are not modified for Phase 1 document control; metadata/workflow are implemented in ProInspect Connect.

### Frappe Payments

- **Canonical repository / publisher:** https://github.com/frappe/payments — Frappe Technologies (`app_publisher = "Frappe Technologies"`).
- **Marketplace:** https://cloud.frappe.io/marketplace/apps/payments.
- **Licence:** MIT.
- **Selected revision:** tag `v16.0.2`, version 16.0.2, SHA `b51f7a9887e1182d114598f0b8ab3ff06150ca0e` (2026-11-30; `version-16` head matches tag).
- **Metadata:** pyproject name `payments`, Python `>=3.14`; deps `paytmchecksum~=1.7.0`, `razorpay~=2.0.0`, `stripe~=10.12.0`, `braintree~=4.20.0`, `pycryptodome>=3.18.0,<4.0.0`, `gocardless-pro~=1.22.0`, `setuptools==84.2.1`. No Node build. No extra system package.
- **Frappe requirements:** `frappe`; ERPNext/HRMS integrations optional.
- **Identifier:** `payments`.
- **Install/migration hooks:** `before_install = payments.utils.before_install`, `after_install = payments.utils.make_custom_fields`; `before_uninstall` removes custom fields; patches exist; scheduler `razorpay_settings.capture_payment`; overrides `Web Form.accept`; `extend_doctype_class` on Web Form.
- **DocTypes:** 10 gateway settings DocTypes (Stripe, PayPal, Braintree, Razorpay, Paytm, GoCardless, Mpesa, Paymob, Payment Gateway, GoCardless Mandate).
- **Permission / guest behaviour:** settings are System Manager; web-form override and guest-facing checkout endpoints (`stripe_checkout`, `braintree_checkout`, `razorpay_checkout`, GoCardless pages) exist for payment flows. ProInspect must not expose these publicly or process real payments; Connect webhook endpoint will authenticate signatures and keep flags off. No raw card details are stored by ProInspect.
- **Outbound connections:** Stripe/PayPal/Braintree/Razorpay/Paytm/GoCardless APIs only when a gateway is configured with test credentials. No gateway configured in Phase 1.
- **Security review:** secrets stored in Frappe Password fields; live test-mode sandbox acceptance outstanding because no test credentials are provided. Mocked webhook verification/status/idempotency/currency/amount tests in ProInspect Connect.

### Frappe Learning

- **Canonical repository / publisher:** https://github.com/frappe/lms — Frappe Technologies (`app_publisher = "Frappe"`).
- **Marketplace:** https://cloud.frappe.io/marketplace/apps/lms.
- **Licence:** AGPL-3.0 (LICENSE/hooks `AGPL`); copyleft obligations require legal review before distribution.
- **Selected revision:** tag `v16.8.0`, version 16.8.0, SHA `85fd526caa8283a18e4a7cf3a2115dba1a88d243` (2026-12-16).
- **Identifier mismatch (verified):** repository/package/pyproject name is `lms`, while `hooks.py` declares `app_name = "frappe_lms"`. Directory/module used for install and verification is `lms`; lock entry name is `lms`; this is recorded as a verified metadata discrepancy, not changed upstream.
- **Metadata:** pyproject name `lms`, Python `>=3.10`; deps `websocket_client~=1.6.4`, `beautifulsoup4>=4.12,<4.16`, `cairocffi==1.5.1`, `fuzzywuzzy~=0.18.0`; apt app deps `libxml2-dev`, `libxslt1-dev`; Node >=22 for frontend build (package name `frappe_lms`).
- **Frappe requirements:** `required_apps = ["frappe/payments"]`; payments must be installed first. Optional ERPNext/HRMS integration not declared.
- **Install/migration hooks:** `after_install` list (`lms.install.after_install` etc.) and `after_migrate`; patches; scheduler jobs; has_permission and permission_query_conditions hooks across courses, enrollments, certificates, quizzes/assignments, files.
- **DocTypes:** 72 incl. LMS Course, Course Chapter/Lesson, LMS Enrollment, LMS Certificate, LMS Quiz/Assignment/Submissions, Batch, Program, Coupon, Live Class.
- **Permission / guest behaviour:** native per-record permission hooks; guest catalogue/API endpoints exist and are gated by `LMS Settings.allow_guest_access` for some endpoints. Cross-user isolation requires verification. ProInspect Phase 1 keeps training/learning flags off and does not invent accreditation rules.
- **Outbound connections:** optional unsplash/demo media and email/notifications; no external calls at import. No real learners/content in Phase 1.
- **Security review:** AGPL obligations; file permission hook; Quiz/assessment access controls; verify synthetic learner isolation and certificate access in disposable CI.

### ERPNext Australian Localisation

- **Canonical repository / publisher:** resolved via Marketplace reference https://cloud.frappe.io/marketplace/apps/erpnext_australian_localisation and official README link `https://github.com/Arus-Info/ERPNext-Australian-Localisation` — publisher metadata/hook contact `frappe.dev@arus.co.in`; Marketplace listing identifies publisher Arus Ignite (Arus Info organization). No `frappe/erpnext_australian_localisation` repository exists (verified 404).
- **Licence:** GPL-3.0 (LICENSE GPL v3, hooks `gpl-3.0`); obligations require legal review.
- **Selected revision:** tag `v16.3.4`, version 16.3.4, SHA `fe3c72b747fdca96dd873bc9105fe7c63eaebe97`. README directs `--branch version-16`; develop head `a3eb9fd` (2026-12-22) is newer but stable release tag `v16.3.4` selected for reproducibility.
- **Metadata:** pyproject name `erpnext_australian_localisation`, Python `>=3.10`, dependencies `pandas` (existing 2.3.3). No Node build (public JS bundle only). No extra system package.
- **Frappe/ERPNext requirements:** `required_apps = ["erpnext"]`; README prerequisite ERPNext v16.0.0+.
- **Install/migration hooks:** `after_install = install.after_install` → `initial_setup`, `create_default_records`, `initial_company_setup`; fixtures custom HTML block; 12 patches (ABN fields, POS fields, bank statement formats, BAS reporting); `doc_events` on Sales/Purchase Invoice, Company (after_insert/on_update), Expense Claim, Payment Entry, Supplier, Employee, Bank Account, Bank Statement Import; boot session; monthly scheduler `tasks.bas_report.create_scheduled_bas_reports`.
- **DocTypes/custom fields:** 16 DocTypes incl. AU BAS Report/Labels/Setup/Entry/Period, AU Tax Code/Determination, Payment Batch/Invoice/Item + ABA generator, AU Bank Statement Format/Mapping, AU Localisation Settings, Income Account for Simpler BAS. Adds custom fields/Property Setters via patches/setup.
- **Compatibility finding / local patch:** upstream `initial_company_setup()` iterates every existing Australian Company on install and rewrites AU Localisation Settings, appending `AU BAS Reporting Period` rows unconditionally; `on_update` also appends duplicate rows. This violates the instruction not to auto-alter existing company accounting settings and is non-idempotent. A local, idempotent build patch (`infrastructure/frappe/patches/fix_erpnext_australian_localisation_company_hooks.py`, applied during the container image build) replaces `apps/erpnext_australian_localisation/erpnext_australian_localisation/overrides/company.py` with inert stub functions that keep the import surface used by `install.py`, `patches/update_reporting_methods_in_bas_report.py` and `hooks.py` intact (`create_simpler_bas_report_setup`, `initial_company_setup`, `after_insert`, `on_update`, `update_aulocalisation_settings` are no-ops; Company doc events are not bound to upstream behaviour); runtime synthetic checks recorded in the final report.
- **Permission / guest behaviour:** roles `AU Localisation Admin`; standard Frappe permissions; no guest endpoint identified. No real BAS submission or supplier payment initiated.
- **Outbound connections:** none at import; BAS scheduling local; bank feeds/bank statement import are manual/optional.
- **Security review:** GPL obligations; hook overrides broad ERPNext documents; must test on synthetic Australian company only and not claim comprehensive Australian compliance.

### Frappe Builder

- **Canonical repository / publisher:** https://github.com/frappe/builder — Frappe Technologies Pvt Ltd.
- **Marketplace:** https://cloud.frappe.io/marketplace/apps/builder.
- **Licence:** MIT.
- **Selected revision:** tag `v1.40.1`, version 1.40.1, SHA `1ecc0a51c50efa68fd5d5c8a2cba5d903f927d30` (2026-11-23).
- **Metadata:** pyproject name `builder`, Python `>=3.10`; deps `jsmin>=3.0.1`, `csscompressor>=0.9.5`, `pandas>=2.3.2,<3`, `duckdb==1.4.3`, `litellm>=1.95.1,<1.104`, `json-repair>=0.30`; Node package engines Node >=20.19.0. No extra system package declared.
- **Dependency compatibility:** Builder pins `duckdb==1.4.3`; existing lock had 1.4.5 from Frappe/Insights `duckdb~=1.4.3`. Re-pinning the shared lock to 1.4.3 satisfies all three and is a verified dependency-compatibility change (not an ecosystem-wide upgrade).
- **Frappe requirements:** `frappe`.
- **Install/migration hooks:** `after_install`, `after_migrate` (standard blocks/themes); patches; scheduler every 10 min for page-view/click ingestion to DuckDB; website generator `Builder Page`; `builder.api.check_app_permission`.
- **DocTypes:** 19 incl. Builder Page, Component, Settings, Client Script, Project Folder, Snapshot, Plugin/Plugin State, Block Template, User Font, AI Model/Provider/Session/Message/Memory/Tool.
- **Permission / guest behaviour:** `Builder Page` is a website generator; published pages can be public; a guest whitelist endpoint exists (`builder.api` line 777) for page tracking/client events; must verify published content does not expose restricted docs/admin routes. AI features require provider credentials; none configured; feature remains disabled.
- **Outbound connections:** optional AI providers via litellm, plugin hub/domain requests, web page view ingestion; disabled/unconfigured in Phase 1.
- **Security review:** no static export assumed; evaluate three integration options (Builder-hosted via controlled Cloudflare routing, export into existing Cloudflare website, independent authoring) in final report; do not replace website or alter DNS.

### Doc Intelligence

- **Canonical repository / publisher:** https://github.com/aravindsprint/doc_intelligence — Aravind Govindaraj (Marketplace listing, LICENSE, hooks). Marketplace reference https://cloud.frappe.io/marketplace/apps/doc_intelligence.
- **Licence:** MIT.
- **Selected revision:** `main` pinned at SHA `7cbdee5ed479a42d39191006493494aeba46de2d` (2026-12-21, merge PR #21), version 1.0.0. No release tags were found; pinned SHA used.
- **Metadata:** pyproject name `doc_intelligence`, Python `>=3.10`; deps `openai>=1.30.0`, `anthropic>=0.25.0`, `pypdf>=4.0.0`, `python-docx>=1.0.0`; prebuilt SPA assets in `public/doc_intelligence_app`; package.json has no build scripts; no extra system package declared.
- **Frappe requirements:** `frappe`; `[tool.bench.frappe-dependencies] frappe = ">=14.0.0,<17.0.0"`; ERPNext optional for draft record creation.
- **Install/migration hooks:** patches `replace_retired_llm_models`, `set_scan_inventory_defaults`; fixtures workspace/report/page/role; scheduler cron every 15 min `fail_stuck_processing_documents`; app_include CSS/JS; website route `/doc-intelligence`.
- **DocTypes:** 4 — AI Document (title, file_attachment Attach, document_type, status, raw_text, extracted fields, AI answer), DI Provider Log, DI Copilot Log, Doc Intelligence Settings (single, Password API key fields, provider/model config, AI scan inventory settings). Permissions: System Manager and `Doc Intelligence User` (read/write/create; no `if_owner`).
- **Permission / guest behaviour — mandatory security findings:**
  1. `Doc Intelligence User` DocType permissions are global (read/write/create all AI Documents); no per-owner/tenant isolation in DocType definition.
  2. API endpoints `get_document`, `ask_document`, `compare_documents`, `extract_entity`, `extract_transaction`, `create_*` fetch documents with `frappe.get_doc` without explicit record permission/owner checks; `delete_document` separately checks owner/manager.
  3. `_create_item` inserts Items with `ignore_permissions=True`; record/purchasing creation paths can bypass create permission for referenced Items; other creation paths use `doc.insert(ignore_permissions=True, ignore_mandatory=True)` in places.
  4. `get_document_stats` uses `frappe.db.count`/raw SQL sums without permission scoping; leaks aggregate counts across users.
  5. `upload_document` accepts any `file_url` without verifying the current user can read that File; queued processing may read another user's private attachment.
  6. Provider API calls send document content to external providers when keys are configured; prompt text includes document content (prompt-injection exposure), though copilot has a two-step propose/confirm boundary and validator.
  7. Guest endpoint `get_csrf_token` returns null for guest (safe); no guest document API.
- **Local mandatory mitigation:** `fix_doc_intelligence_security.py` patch (applied twice during image build, offline-tested) enforces record read/write checks and owner-or-System-Manager access for AI Document APIs, restricts `Doc Intelligence User` DocType permissions to `if_owner=1`, validates File access/ownership on upload, scopes stats, and keeps copilot/record creation permission-respecting (removes `ignore_permissions` item bypass). Provider keys remain unconfigured and `integrations.doc_intelligence` feature flag defaults off; no real processing until separate security/provider approval.
- **Outbound connections:** configured provider APIs (Groq, Gemini, Cerebras, OpenRouter, Mistral, DeepSeek, Claude, OpenAI), optional model listing; no calls while keys unset. Background worker processes queued AI Document. No real data/test with real customer info.

### DocStudio

- **Canonical repository / publisher:** https://github.com/Inderajeet/docstudio — Inderajeet (Marketplace listing publisher Cip Studioz). Marketplace reference https://cloud.frappe.io/marketplace/apps/docstudio.
- **Licence:** MIT (LICENSE template text; hooks `mit`).
- **Selected revision:** tag `v1.0.1`, version 1.0.1, SHA `cae9c6aefcb66ca148cb7cfc624c0d43bead9886`; `main` head `d629236` (2026-10-02) post-dates tag but only docs-site change; stable `v1.0.1` selected.
- **Metadata:** pyproject name `docstudio`, Python `>=3.10`; dependency `python-docx>=1.1.0`; bundled JS/CSS (`app_include_js = docstudio.bundle.js`); no Node build required for install; no system package.
- **Frappe requirements:** `frappe` (`>=15,<17`), `required_apps = []`.
- **Install/migration hooks:** `after_install`/`after_migrate` sync standard themes/templates via `docstudio.install`; `boot_session` adds `bootinfo.docstudio` (enabled/allowed/excluded); patches exist; no scheduler/outbound calls; global form hooks add Preview & Edit button for supported doctypes, excluding DocStudio own DocTypes and configured exclusions.
- **DocTypes:** 9 incl. DocStudio Template, Theme, Field Mapping, Terms Block, Terms DocType, Document Version, Settings, Excluded DocType, Role.
- **Permission/security review (from source + upstream tests):** `check_access()` enforces allowed-role setting, supported DocType (not child/single/virtual/own module/excluded) and record `check_permission(ptype)`; `can_write()` requires `docstatus == 0` and write permission; `resolve_save_mode()` forces Document Only for submitted/cancelled/read-only records; save applies patch and `doc.save()` only after `check_permission("write")` and optimistic `modified` timestamp check; download requires record access; attach requires write permission; generated DOCX saved as private File (`is_private=1`) attached to record/version; rich text sanitized; template update requires System Manager. No guest endpoints/outbound connections. Submitted-record protection and cross-user access are tested in disposable CI; real Documenso signing not initiated.
- **Integration:** DocStudio remains document authoring/preview; Documenso remains approved signing platform (disabled adapter). Prototype templates are not approved business templates.

## Evaluation applications

### PropMS

- **Canonical repository / publisher:** https://github.com/Aakvatech-Limited/PropMS — Aakvatech (`info@aakvatech.com`). Marketplace https://cloud.frappe.io/marketplace/apps/propms.
- **Licence conflict (mandatory finding):** `hooks.py` declares `app_license = "MIT"`, but repository `LICENSE` file contains only `License: GPL` and GitHub API reports `NOASSERTION`. No consistent licence text; legal clarification required before any adoption.
- **Selected revision:** `version-16-hotfix` pinned at `e5200c7075dee14e1ae8f4c058381930b73dafe0` (2026-12-22, version 16.50.3); `version-16` head `5091ece` (2026-12-01) and historical v13–15 branches exist.
- **Metadata:** pyproject name `propms`, Python `>=3.10`, no runtime Python deps; bench frappe-dependencies `frappe >=16,<17`, `erpnext >=16,<17`; package.json (tests only, no frontend build needed); no system deps.
- **Required apps:** frappe, erpnext (`required_apps` not declared in hooks, declared in pyproject bench dependencies; ERPNext accounting integration used).
- **CSF_TZ finding:** no `CSF_TZ` references remain in the selected v16 source or README; historical CSF_TZ dependency is not mandatory in the selected revision.
- **Hooks/DocTypes:** after_install/after_migrate run custom field/property-setter JSON creation; before_migrate validates property setters; after_uninstall cleanup; 48 DocTypes; broad `doc_events` on Sales Invoice/Order/Issue/Company/Meter Reading etc.; daily/cron scheduler for lease status, lease expiry, rent increments, lease invoice schedules; fixtures not used for property setters. Custom fields/property setters modify standard ERPNext DocTypes (Issue, Sales Invoice, Company, Material Request, Item, Quotation) — must review migration/conflict risk with Australian Localisation custom fields.
- **Permission/guest/outbound:** `propms.navigation.has_app_permission`; standard DocType permissions need inspection in evaluation; no guest routes/outbound integrations found in hooks; Tanzania-specific accounting/localisation (tax/withholding/lease settings) present and conflicts/overlaps with Australian Localisation need assessment.
- **Security review:** licence ambiguity fails mandatory gate; custom field/property setter broad changes; no CSF_TZ dependency; isolated evaluation only, not shared manifest.

### Frappoint

- **Canonical repository / publisher:** https://github.com/navariltd/frappoint — Navari LTD (`solutions@navari.co.ke`). Documentation https://docs.navari.co.ke/frappoint/installation. Marketplace https://cloud.frappe.io/marketplace/apps/frappoint.
- **Licence:** AGPL-3.0.
- **Selected revision:** `version-16` pinned at `13fb43ad7e4d0fe7de6f40ab7ab8f686f2d513b2` (2026-12-20), `__version__` 0.0.1; newest tag `v16.0.4` (747a88a, 2026-11-02) is older than selected branch head. Tags v16.0.1–v16.0.4 exist.
- **Metadata:** pyproject name `frappoint`, Python `>=3.14` (verified; instruction guidance confirmed), no Python third-party deps; package.json with Yarn portal builds (Node not constrained in package.json; bench/yarn tooling required); no system deps declared.
- **Required apps (hooks):** `frappoint` requires `frappe/erpnext`, `frappe/hrms`, `frappe/payments` — all present in expanded approved candidate; no baseline upgrade needed.
- **Identifier:** `frappoint`.
- **Hooks/DocTypes:** 34 DocTypes incl. Service Provider, Service Provider Service/Assignment/Shift/Slot/Shift Assignment, Service Appointment, Service Booking/Item, Payment/Payment Reference, Guest, Lost Reason, Availability Counter, Booking Desk Settings, Service Appointment Settings/Event Log; after_install setup; fixtures; website routes `/frappoint`, `/portal`, `/booking_desk`; scheduler every minute (`expire_pending_payment_holds`), hourly availability counter refresh, daily slot purge/replenish; HRMS leave sync doc_events; ERPNext payment/invoice integration; guest booking APIs; hospitality functionality exists and must be disabled.
- **Permission/guest/outbound:** `check_app_permission` disables website users; guest portal/booking endpoints; payment gateway via Payments; notifications/calendar optional. Security findings: guest booking surface, concurrent slot allocation requires transaction test, hospitality features must be disabled, no ProInspect geographic/travel/accreditation fields native.
- **Security review:** AGPL; booking conflict/transaction safety; permission isolation; not added to shared manifest.

### Frappe Appointment

- **Canonical repository / publisher:** https://github.com/rtCamp/frappe-appointment — rtCamp (`frappe@rtcamp.com`). Marketplace https://cloud.frappe.io/marketplace/apps/frappe_appointment.
- **Licence:** AGPL-3.0.
- **Selected revision:** tag `v1.3.5` = version-16 branch head `20b8a2af10bab58b07b06dcfd5ed1921244b34fe` (2026-12-21), version 1.3.5.
- **Metadata:** pyproject name `frappe_appointment`, Python `>=3.14,<3.15`, deps `ics~=0.7.2`, `tatsu==5.16.0`; Node frontend build (package.json); no extra system package declared.
- **Frappe requirements:** hooks `required_apps` commented out; bench frappe-dependencies `frappe >=15,<17`; optional HRMS leave integration, Google Calendar/Meet and Zoom integrations, CRM comparison target.
- **Hooks/DocTypes:** 7 DocTypes (Appointment Group, Appointment Settings, Appointment Slot Duration, Appointment Time Slot, Event Doctype Link, Members, User Appointment Availability); `after_install` imports templates/default settings; `after_app_install` creates optional HRMS custom fields; `after_migrate`/after_sync tasks; overrides Event class, Google Calendar, Customize Form; has_permission on Event; Leave Application doc events; monkey_patch on import; scheduler; `/schedule` route; guest API endpoints (`allow_guest=True`) for slot availability/booking; Google Calendar webhook override and outbound `requests.post` to configured appointment_group webhook.
- **Security review:** AGPL; overrides core Event/Calendar permissions; guest endpoints authentication/CSRF/permission review; no actual meetings/calendar events created in Phase 1; Google/Zoom credentials not configured.

### Frappe Suite

- **Canonical repository / publisher:** https://github.com/frappe/suite — Frappe Technologies. Marketplace https://cloud.frappe.io/marketplace/apps/suite.
- **Licence:** AGPL-3.0.
- **Selected revision:** `develop` pinned at `ed8b1a798107d3e2feabd1eba975cbf9887fd0e7` (2026-12-23), version 0.1.0 (early/WIP platform; tag `v0.1.0` older commit `6eaba00`).
- **Metadata:** pyproject name `suite`, Python `>=3.14,<3.15`; frappe `>=16.62,<18`; direct deps include `av>=12`, `mimemapper==0.4.1`, `pymupdf>=1.24`, `boto3~=1.43.29`, `pycrdt==0.14.8`, `lxml~=6.1`, `PyJWT>=2.8`, `regex`, `beautifulsoup4>=4.13.5,<5`, `lmdb~=1.7.1`, `wrapt`, `msgpack`, `isodate`, `tantivy~=0.26.0`, `icalendar~=6.1`, `pydenticon`, `jmaplib[push]~=3.0.1`, `openpyxl~=3.1.5`, `anthropic>=0.40`; submodules `frappe-ui`, `flock`; Node >=20.19 frontend; SFU/recorder/collab server components (native/Node contexts) and external Mailroom/Stalwart JMAP/Suite Cloud for mail.
- **DocTypes/surfaces:** 95 DocTypes across Drive, Writer, Sheets, Slides, Meet, Mail (JMAP), Calendar, Contacts; routes `/suite`, `/drive`, `/slides`, `/sheets`, `/writer`, `/mail`, `/meet`, `/calendar`, `/contacts`, `/book`, plus redirects to auth/mail APIs; extensive guest endpoints (calendar booking, sheets sync, drive links); many background workers and external services.
- **Dependency compatibility finding:** expanded approved lock resolves `boto3==1.45.8` (via Builder's `litellm`), which conflicts with Suite's `boto3~=1.43.29` (`>=1.43.29,<1.44`). Suite cannot be co-installed in the approved shared manifest without dependency resolution or baseline change, forbidden for an evaluation app. Independent config only; no shared runtime addition.
- **Security/architecture:** persistent file storage, SFU/recorder/WebSocket services, SMTP/JMAP/mail infrastructure, background workers, resource consumption far beyond small development host; AGPL; data portability/backup complexity; guest surfaces need separate review; owner decision required on productivity platform vs Google Workspace/Wiki/DocStudio/Documenso.

## Excluded applications

- **Raven** (`https://github.com/frappe/raven`, AGPL-3.0): excluded by owner scope; not locked, not built, not installed.
- **Group D deferred applications:** no approved identifiers exist in this repository; excluded/deferred pending an explicit owner decision.

## Source verification commands

Evidence was gathered read-only via GitHub API (`repos/{owner}/{repo}`, `/commits/{ref}`, `/tags`, `/contents/...`, `/git/trees/...?recursive=1`) and shallow source checkouts at the selected SHAs in `/tmp/pi-upstream` (working scratch only, never committed). Dependency resolution used `uv pip compile --python-version 3.14 --python-platform aarch64-unknown-linux-gnu` against existing pinned constraints; results are recorded in the dependency register and final report.
