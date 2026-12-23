# ProInspect Connect

Central ProInspect Frappe application. Phase 1 provides technical foundations only:
canonical API envelopes, request correlation, technical feature flags that default
off, idempotency helpers, provider adapters, webhook signature verification,
append-only technical audit records and versioned API endpoints.

No property, tenancy, accounting, pricing, service or operational business rules
are defined here. Business DocTypes and workflows require approved requirement
identifiers before implementation. The application does not embed credentials,
signing keys or production data.

## Layout

- `proinspect_connect/hooks.py`: Frappe app hooks and migration wiring.
- `proinspect_connect/core/`: framework-independent technical contracts, feature
  flags, rate limiting and redaction helpers.
- `proinspect_connect/adapters/`: provider-independent adapter base plus Keycloak
  and Documenso technical adapters. Disabled by default.
- `proinspect_connect/api/v1.py`: versioned whitelisted endpoints (health and
  capabilities). No business endpoints exist.
- `proinspect_connect/api/webhooks.py`: verified Documenso webhook receiver that
  stores only deduplication metadata, never raw signer payloads.
- `proinspect_connect/proinspect_core/doctype/`: technical DocTypes only.
- `proinspect_connect/patches/`: migration patches; v0.1 initialises disabled
  technical feature flag records.
- `tests/`: offline unit checks requiring no Frappe site, database or Docker.

## Compatibility

The app declares Frappe Framework as its required app and targets the pinned
Frappe 16 baseline recorded in `infrastructure/frappe/sources.lock.json`
(`localApps`). It is included in the candidate image build inputs
(`Containerfile` local-apps copy/install/verify plus workflow build-context
copy), not in the historical verified baseline image, and not installed in the
existing development site by this change. The build backend is pinned to
`flit_core==3.12.0` for editable installation in the candidate build.

## Installation (candidate acceptance only; not executed on the live site)

```bash
# Installed during disposable candidate site acceptance and the authorized
# candidate upgrade; for a manual approved-candidate check:
bench --site test-frappe.proinspect.systems install-app proinspect_connect
bench --site test-frappe.proinspect.systems migrate
```

Do not run these commands against the existing site without an authorised
maintenance window, backup and recovery rehearsal. Configure the Documenso webhook
secret through private site configuration (`proinspect_documenso_webhook_secret`),
never in source control.

## Offline tests

```bash
python3 -m unittest discover -s services/frappe/proinspect_connect/tests -p 'test_*.py'
```

Phase 1 closeout evidence: 12 offline tests passed on 2026-12-23, and 8 lock/guard regression tests pass. The app is included in candidate build inputs/locks, but no candidate image has been built or published and no site has it installed (acceptance E2 blocked, OB-06); no runtime API/webhook/SSO test has been performed. See the [independent audit report](../../../docs/implementation/phase1-independent-review.md), [open blockers register](../../../docs/registers/OPEN_BLOCKERS_REGISTER.md) and [API/contracts architecture](../../../docs/architecture/API_AND_CONTRACTS.md).
