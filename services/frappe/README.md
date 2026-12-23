# Frappe integration environment

## Historical verified baseline (preserved)

The existing development site `test-frappe.proinspect.systems` runs the historical verified image `ghcr.io/info-rbp/proinspect-frappe@sha256:5e043088f96e9d177ed5323053222db2b4213b5d84dc306d87cadc818999774c` (source commit `b596cff7dc295b803d1ab4000aaed814d1344e05`, workflow run `51263508606`, local tag `proinspect/frappe:16-verified-baseline`). The baseline includes Frappe 16.68.0, ERPNext 16.64.0, HRMS 16.61.0, CRM 16.10.0, Helpdesk 16.3.0, Insights 3.52.2, Telephony 0.0.1 and Flow 0.1.31. `infrastructure/frappe/verified-build.json` is unchanged.

Preserve the operational environment: containers `proinspect-frappe` and `proinspect-runtime`, network `proinspect-runtime-frappe`, volume `proinspect-frappe_sites`, site and historical image layers (~11 GB). Never run `docker compose down -v`, prune Docker volumes/images, recreate the site or reinstall apps outside an authorized maintenance window.

## Candidate foundation (not built/deployed)

- Exact source/Python locks in `infrastructure/frappe/{sources.lock.json,python.lock}` and audit `lock.py`; static tests `test_phase1.py`.
- Permanent supervised Flow lifecycle with `procps`, shared disposable socket volume, callback/Redis settings in `phase1.py` and `infrastructure/runtime/compose.frappe.yaml`.
- Release channels in `.github/workflows/build-frappe.yml`: candidate builds publish only immutable `sha-<commit>` after disposable site acceptance of the complete intended application set (seven pinned upstream apps plus local apps from the lock); `accept` and `approve` verify an existing digest behind protected environments; `16-dev` promotion does not rebuild. Protected environments were not configured/verified and no workflow was dispatched.
- Operator CLI/tooling: `infrastructure/runtime/scripts/frappe.py`, `frappe_ci.py`, `validate-pins.py`, `validate-compose.py`; 24-step operator runbook in [docs/operations/DEPLOYMENT_SEQUENCE.md](../../docs/operations/DEPLOYMENT_SEQUENCE.md).

## Shared frontend and APIs

Frappe remains the authoritative site for Desk/ERPNext/CRM/Helpdesk/HRMS/Insights. ProInspect Core integrates through narrow authenticated APIs; no direct cross-database writes. Shared frontend shells, API/contracts and private storage foundations live under `packages/` and `core/`.

## Candidate custom app

`services/frappe/proinspect_connect` is the central ProInspect technical Frappe app (disabled-by-default flags, technical DocTypes, contracts/adapters, endpoints, SSO setup, 12 offline tests). It is declared in `infrastructure/frappe/sources.lock.json` under `localApps` and included in candidate build inputs: the workflow copies it into the build context, the Containerfile installs it editable and verifies the complete intended application set, and disposable site acceptance installs and migrates every app in the manifest. It is not in the historical verified baseline image, no candidate image has been built or published, and it is not installed on any site; site installation/runtime acceptance remains E2/OB-06. See its [README](proinspect_connect/README.md).

## Evidence and open blockers

See [phase1-infrastructure-results.md](../../docs/implementation/phase1-infrastructure-results.md) (earlier detailed INF evidence with reconciliation note), [phase1-closeout-results.md](../../docs/implementation/phase1-closeout-results.md), [OPEN_BLOCKERS_REGISTER.md](../../docs/registers/OPEN_BLOCKERS_REGISTER.md) and [Frappe integration guide](../../docs/integrations/FRAPPE.md). No candidate image build, candidate site acceptance, migration, promotion or cutover was executed in the 2026-12-23 closeout.
