# Dependency graph

Source of truth: [`infrastructure/frappe/sources.lock.json`](../../infrastructure/frappe/sources.lock.json) (`apps` order = install/dependency order; `localApps` installed after upstream apps). `apps.json` is generated from the same lock; Python pins live in `infrastructure/frappe/python.lock`.

## Approved candidate application dependency graph

```mermaid
graph TD
  frappe["frappe 16.68.0 (1e59ebb)"]
  erpnext["erpnext 16.64.0 (d227589)"]
  hrms["hrms 16.61.0 (89e50d1)"]
  crm["crm 16.10.0 (3f710ff)"]
  telephony["telephony 0.0.1 (ce3eed5)"]
  helpdesk["helpdesk 16.3.0 (937f42f)"]
  insights["insights 3.52.2 (92b117a)"]
  wiki["wiki 3.7.0 (4ddc7dc)"]
  payments["payments 16.0.2 (b51f7a9)"]
  lms["lms 16.8.0 (85fd526) hooks app_name=frappe_lms"]
  au["erpnext_australian_localisation 16.3.4 (fe3c72b)"]
  builder["builder 1.40.1 (1ecc0a5)"]
  di["doc_intelligence 1.0.0 (7cbdee5)"]
  ds["docstudio 1.0.1 (cae9c6a)"]
  connect["proinspect_connect 0.1.x (local)"]
  flow["frappe-flow 0.1.31 (same commit as frappe)"]

  erpnext --> frappe
  hrms --> frappe
  hrms --> erpnext
  crm --> frappe
  telephony --> frappe
  helpdesk --> frappe
  helpdesk --> telephony
  insights --> frappe
  wiki --> frappe
  payments --> frappe
  lms --> frappe
  lms --> payments
  au --> erpnext
  builder --> frappe
  di --> frappe
  ds --> frappe
  connect --> frappe
  flow --> frappe
```

Installation order in `sources.lock.json`:

1. `frappe`
2. `erpnext` (requires frappe)
3. `hrms` (requires frappe, erpnext)
4. `crm` (requires frappe)
5. `telephony` (requires frappe)
6. `helpdesk` (requires frappe, telephony)
7. `insights` (requires frappe)
8. `wiki` (requires frappe)
9. `payments` (requires frappe)
10. `lms` (requires frappe, payments — LMS hooks require `frappe/payments`, so payments must precede lms)
11. `erpnext_australian_localisation` (requires erpnext)
12. `builder` (requires frappe)
13. `doc_intelligence` (requires frappe)
14. `docstudio` (requires frappe)
15. local `proinspect_connect` (requires frappe)

`lock.py validate_manifest` enforces that every `requires` entry appears earlier in the lock; `bench init --apps_path=/opt/frappe/apps.json` installs apps in `apps.json` order (apps[1:]); `phase1.py verify-image` imports every app directory; `frappe_ci.py` installs every app in lock order and runs a second no-op install pass to verify idempotency.

## Python dependency notes (expanded lock)

- Base existing pins: 223 lines; expansion re-resolved with existing pins as constraints and added 44 transitive/direct distributions plus 7 new app pins, retaining the 8 existing git app pins (Frappe, ERPNext, HRMS, CRM, Telephony, Helpdesk, Insights, frappe-flow). Final lock: 269 pins in `python.lock`; `duckdb` re-pinned 1.4.5 → 1.4.3 (Builder `==1.4.3`; Frappe/Insights `~=1.4.3`).
- Changed existing pin: `duckdb` 1.4.5 → 1.4.3 (Builder `==1.4.3`; Frappe/Insights `~=1.4.3`).
- New direct dependencies: Payments (`stripe`, `braintree`, `razorpay`, `paytmchecksum`, `pycryptodome`, `gocardless-pro`, `setuptools`), Learning (`websocket-client`, `cairocffi`, `fuzzywuzzy`; `beautifulsoup4` already pinned), Builder (`jsmin`, `csscompressor`, `litellm`, `json-repair`; `pandas` already pinned), Doc Intelligence (`openai`, `anthropic`; `pypdf`/`python-docx` already pinned), DocStudio (no new pins), Wiki (no new pins), AU Localisation (no new pins).
- Full transitive set: `anthropic`, `boto3`, `botocore`, `braintree`, `cairocffi`, `csscompressor`, `docstring-parser`, `fastuuid`, `fsspec`, `fuzzywuzzy`, `gocardless-pro`, `h2`, `hf-xet`, `hpack`, `httpcore2`, `httpx2`, `huggingface-hub`, `hyperframe`, `importlib-metadata`, `jiter`, `jmespath`, `jsmin`, `json-repair`, `jsonschema`, `jsonschema-specifications`, `litellm`, `openai`, `paytmchecksum`, `pycryptodome`, `pydantic-settings`, `python-dotenv`, `razorpay`, `referencing`, `rpds-py`, `s3transfer`, `setuptools`, `sniffio`, `stripe`, `tiktoken`, `tokenizers`, `truststore`, `websocket-client`, `zipp`.

## Isolated evaluation dependency graphs

- **PropMS profile:** approved base set + `propms` (requires frappe, erpnext); no new third-party deps. Tests co-installation with `erpnext_australian_localisation`.
- **Frappoint profile:** approved base set + `frappoint` (requires frappe, erpnext, hrms, payments); no new third-party deps; Yarn portal/booking-desk builds.
- **Frappoint tag note:** selected `version-16` SHA `13fb43ad` (2026-12-20) is newer than tag `v16.0.4` (`747a88a`, 2026-11-02); `__version__` still 0.0.1.
- **Frappe Appointment profile:** approved base set + `frappe_appointment` (requires frappe; HRMS/CRM optional); requires extra resolved pins for `ics==0.7.2`, `tatsu==5.16.0` and transitive deps recorded in the evaluation profile.
- **Frappe Suite:** not added to approved lock. Requires `boto3~=1.43.29`, conflicting with approved lock's `boto3==1.45.8`; independent evaluation config only, plus external Mailroom/SFU/recorder/collab services and submodules.
- **Excluded:** Raven and Group D are absent from all manifests and workflows.

## Control rules for future changes

1. Update only `sources.lock.json` (source of truth), then regenerate `apps.json`; do not hand-edit `apps.json` independently.
2. Update `python.lock` with exact pins; `lock.py verify` compares the installed distribution set exactly against `python.lock` plus local apps.
3. Do not combine failing evaluation apps into the shared manifest; use the isolated evaluation workflow (`infrastructure/evaluations/`, `.github/workflows/evaluate-frappe.yml`).
4. Never publish evaluation images to the accepted channel; only `build-frappe.yml` candidate job publishes immutable `sha-<commit>` tags after disposable acceptance, and `approve` is required for `16-dev`.
