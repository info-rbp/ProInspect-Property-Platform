# Final Phase 1 implementation plan — application expansion

Plan created 2026-12-24 on branch `phase1/expansion-baseline-application-register` from `main` at `655f22aa8c9bcd59b6ea27ee2203c156d3978ec7`. This is an execution plan and checkpoint record; final outcomes are in [phase1-application-expansion-results.md](phase1-application-expansion-results.md) and [phase1-final-acceptance.md](phase1-final-acceptance.md).

## Objectives and constraints

Complete the technical application ecosystem while preserving the accepted Cloudflare foundation, verify compatible approved applications through remote ARM64 disposable acceptance, evaluate selected alternatives in isolation, and establish the Wiki document-control and specification-retrieval foundation for Phase 2. No paid services, Cloudflare plan changes, DNS changes, local Docker restarts/builds, Frappe promotion to `16-dev`, or unapproved Phase 2 business workflows.

## Work packages and sequence

| Step | Branch / PR | Scope | Status |
| --- | --- | --- | --- |
| 0 | baseline `main` | Verify `655f22aa…`; verify owner-actioned Workers Builds disconnection via Cloudflare API; verify live Cloudflare host/API health | Completed (evidence in blockers/Cloudflare results) |
| A | `phase1/expansion-baseline-application-register` | Reconcile OB-01/02/06/07/08/10/11/18/19/20/21; create application decision register, inventory, upstream source/version register, compatibility matrix, dependency graph, expansion plan, acceptance register | In progress |
| B | `phase1/expansion-wiki` | Lock Wiki v3.7.0; add lock support for verified non-Frappe orgs; ProInspect Connect controlled-document metadata, publication workflow, private-by-default access, 10 knowledge areas, spec retrieval API, tests; Wiki document-control and retrieval guides; trigger Batch 1 remote build | Planned |
| C | `phase1/expansion-payments-learning` | Lock Payments v16.0.2 + LMS v16.8.0; payment webhook/auth/idempotency/status/currency/reconciliation/audit foundations; learning status/accreditation contracts; synthetic tests; gap analysis | Planned |
| D | `phase1/expansion-au-builder` | Lock Australian Localisation v16.3.4 + Builder v1.40.1; idempotency/existing-company safety patch; compliance gap register; Builder integration options and synthetic verification | Planned |
| E | `phase1/expansion-doc-apps` | Lock Doc Intelligence 1.0.0 + DocStudio 1.0.1; mandatory Doc Intelligence security hardening patch; full security assessment; document/editable-document integration contracts | Planned |
| F | `phase1/evaluations-propms-frappoint` | Isolated eval profiles (PropMS, Frappoint), evaluation workflow (no accepted publication), reports, scoring, dependency/licence findings | Planned |
| G | `phase1/evaluations-appointment-suite` | Isolated eval profile (Appointment), Suite independent architecture/dependency assessment, reports, consolidated evaluation decision matrix | Planned |
| H | `phase1/combined-candidate-acceptance` | Trigger remote ARM64 combined candidate build after Batch 1 evidence and merged changes; verify disposable install/migration/routes/permissions/backup/restore; record immutable digest; preserve previous candidate | Planned |
| I | `phase1/final-acceptance-handover` | Update final acceptance, application expansion results, Wiki readiness report, blockers/registers, backup/rollback guide, environment/security/licensing docs, Phase 2 handover; final merge and report | Planned |

## Approved applications and batch order

1. **Batch 1:** Wiki (highest priority, independently buildable).
2. **Batch 2:** Payments, then Learning (Payments dependency order verified from LMS `required_apps`).
3. **Batch 3:** ERPNext Australian Localisation and Builder.
4. **Batch 4:** Doc Intelligence and DocStudio (conditional on security hardening patch/tests).
5. **Batch 5:** Combined approved candidate.

Evaluation workstream: PropMS, Frappoint (priority); Frappe Appointment (standard); Frappe Suite (independent). None enters the accepted shared manifest; adoption requires a separate owner decision.

## Mandatory gates

- Source/publisher/licence/immutable commit verified; no invented URLs/tags/SHAs.
- Exact dependency lock resolvable on Python 3.14 without unapproved baseline upgrades; Docker/Containerfile build reproducible with pinned base images.
- Security review complete; mandatory security/data-isolation failures override scores and block inclusion.
- Disposable-site clean install, idempotent second install, migrations, frontend assets, routes, permissions/data isolation, backup and restore.
- Existing application regressions (Flow workers, scheduler, helpdesk defaults, ProInspect Connect) remain passing.
- Cloudflare foundation remains green; verifier improved to derive feature/service expectations from controlled configuration and verify active deployment provenance where supported.
- Documentation/registers reconciled with actual evidence; no blocked item reported as complete.

## Verification and remote-build strategy

- Lightweight local checks only on the host: `npm test`, Python offline suites, `lock.py audit`, `test_phase1.py`, `actionlint`, `shellcheck`, `git diff --check`.
- Resource-intensive ARM64 image build, app asset builds, Frappe site provisioning/acceptance, backup/restore and isolated evaluations run on GitHub Actions `ubuntu-24.04-arm` runners only.
- Never overwrite a published immutable tag; preserve `ghcr.io/info-rbp/proinspect-frappe@sha256:2e9511aaefcba882118590bb29039d0427a679402805c97452e9f3e8ab6527f9` (tag `sha-efa21af4…`) and historical `verified-build.json`.
- No automatic `16-dev` promotion. Only manual protected `accept`/`approve` jobs can promote an existing digest.

## Checkpoint protocol

After each material milestone: commit changes, push branch, open/merge PR after required checks, record run IDs/digests/outcomes in registers, and update this plan/acceptance register. External blockers are recorded exactly and independent work continues without indefinite correction cycles.
