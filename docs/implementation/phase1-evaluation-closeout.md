# Phase 1 independent application evaluation

**25 December owner update:** all four applications approved for installation/use, PropMS licence discrepancy accepted for intended use, Suite independent infrastructure requested. Comprehensive application testing deferred to final testing stage. Prior evaluation results and recommendations below remain historical as executed; current [owner-approved scope](phase1-owner-revised-scope.md) supersedes proposed non-adoption decisions.

25 December 2026. Source-level review at exact selected revisions, plus separate disposable ARM64 workflows prepared for two booking candidates. **Both isolated runtime jobs passed on 25 December 2026; neither is adopted.** Evaluation is not adoption. No candidate is added to the shared application lock or published as an image.

## Candidate boundary and source evidence

| Candidate | Verified source | Findings and decision boundary |
|---|---|---|
| PropMS | `e5200c7075dee14e1ae8f4c058381930b73dafe0` | Frappe and ERPNext v16, no declared CSF_TZ dependency. Licensing metadata conflict remains a mandatory adoption/install gate. Study data-model relationships only. |
| Frappoint | `13fb43ad7e4d0fe7de6f40ab7ab8f686f2d513b2` | Python >=3.14, Frappe v16, ERPNext/HRMS/Payments. Tenant-facing routes marked guest; service/provider/unit/shift/allocation/slot/booking primitives. Prioritise separately; must verify simultaneous bookings, role/guest isolation, buffers/travel and contractor eligibility. No real payment integrations. |
| Frappe Appointment | `20b8a2af10bab58b07b06dcfd5ed1921244b34fe` | Python 3.14, Frappe 15–16, `ics~=0.7.2`, `tatsu==5.16.0`. Verified wheel dependencies can be met by isolated `ics==0.7.2`, `tatsu==5.16.0`, `arrow==1.4.0` plus the existing python-dateutil/six/attrs/tzdata. Event, calendar and leave overrides have cross-app risk. Evaluate separately; do not configure actual Google/Zoom. |
| Frappe Suite | `ed8b1a798107d3e2feabd1eba975cbf9887fd0e7` | Python 3.14, Frappe >=16.62; boto3 `~=1.43.29` excludes approved `1.45.8`. Mail, Meet, Drive, Writer, Sheets and Slides bring separate data and service dependencies. Recommend formal deferral from shared runtime, no dependency downgrade. |

## PropMS structural inventory (no code reuse or licence conclusion)

- Property is a hierarchy with parent Property, unit owner Customer, Unit Type, status, company/cost centre, unit assets and amenities; there is also a separate Property Unit with Contact owner. Map against the approved ProInspect property identity before deciding reuse.
- Lease references Property, Company, Customer/Contact, lease items, invoice schedule, security-deposit Payment Entry and currency, status, amendments/renewals. Lease Invoice Schedule references Sales Invoice and Sales Order. These are promising relationships, not evidence of WA trust accounting suitability or legal compliance.
- Property Meter Reading references Meter, Item and Customer; management settings reference Company, payment mode and deposit/damage Items. Key/Key Set, security attendance, outsourcing shifts, assets, insurance and Exit exist; Exit links to Lease.
- No imported schemas, names, private data or reused code. Assess whether duplicate property/unit entities and direct accounting hooks conflict with the chosen ProInspect canonical property and ERPNext Australian accounting model. Record licence clarification and owner decision before any runtime installation.

## Weighted evaluation framework

Score each criterion 0–5 only when its corresponding evidence is available. A dash means not verified; do not convert unknown to zero or publish a final numeric score. Mandatory licensing, security and compatibility gates override every score. Weights sum to 100.

| Criterion | Weight | PropMS | Frappoint | Appointment | Suite |
|---|---:|---|---|---|---|
| ProInspect domain fit | 25 | Property/lease model source promising | Operational service/resource model source promising | Meeting/calendar model source promising | Productivity overlap; not property workflow |
| Core-version/dependency fit | 20 | v16 static match | v16 static match | static match, additional dependencies | Conflicting boto3 pin |
| User/tenant isolation and security | 20 | Not verified | Guest surface; selected booking tests passed, broader isolation pending | Event permission and leave tests passed; broader isolation pending | Sensitive collaborative data; not verified |
| Integration and operational fit | 15 | Accounting overlap unknown | Resource/payment/HRMS hooks, route and travel gap | Calendar/leave hooks; overlap with Frappoint | Multiple independent external services |
| Cost and persistent infrastructure | 10 | Not verified | Shared stack demonstrated in disposable CI; persistent host pending | Shared stack demonstrated in disposable CI; persistent host pending | Additional persistent services required |
| Licence/compliance readiness | 10 | Mandatory gate blocked | AGPL review pending | AGPL review pending | AGPL review pending |
| Final weighted score | 100 | Not evaluated | Partial evidence; no final score | Partial evidence; no final score | Not evaluated; compatibility gate fails |

## Executable checks

The `Isolated Frappe booking evaluations` workflow uses immutable historical 13-app source inputs, one additional app per disposable ARM64 job, and pinned app dependencies. It has read-only repository permissions, no registry login/push, no live data or payment/calendar credentials, no persistent deployment, and teardown of the project volumes. It runs the baseline disposable install/migrate/restore and selected upstream tests for booking transactions, availability/projections, group availability, private Event permissions and leave overrides. The evidence is the exact run/job/module, not this plan. A successful upstream suite is not proof of ProInspect-specific geospatial routing, Australian timezone behavior, contractor qualification, or production integration.

Next gates after those results: run simultaneous availability and booking holds against one synthetic provider to prove conflict prevention; Perth no-DST and cross-zone bookings; private vs guest records, unauthorized metadata/links, disabled hospitality-only flows; simulated payment callbacks (no real transactions), plus contractor eligibility, geographic/travel buffer and reassignment requirements once the Phase 2 specification is approved. Evaluate Appointment independently against synthetic meetings/leave/availability and no external calendar credentials, never alongside Frappoint. Make a single booking-engine/meeting-boundary recommendation using verified results. No adoption without owner approval.


## Verified isolated results — 25 December 2026

[Workflow 51731802738](https://github.com/info-rbp/ProInspect-Property-Platform/actions/runs/51731802738), source 4f4dffbe32157ca8c1f1afb384f544d5fa3436a3, both jobs successful. Each separately built ARM64, installed its app with the 13-app baseline, migrated, backed up, restored and passed health checks. No registry publication.

| App | Job and actual image ID (not registry digest) | Passed test modules | Build-log artifact |
|---|---|---|---|
| Frappoint | [159922333135](https://github.com/info-rbp/ProInspect-Property-Platform/actions/runs/51731802738/job/159922333135), sha256:4fc2231be22b17e17c4807b5924f43e4f1a2621cf4ab62892f828416a6b92d2e | frappoint.tests.test_booking_transaction_service; frappoint.frappoint.api.test_slot_availability; frappoint.frappoint.services.test_availability_projector | 17828798465 |
| Frappe Appointment | [159922333441](https://github.com/info-rbp/ProInspect-Property-Platform/actions/runs/51731802738/job/159922333441), sha256:5b266b165dc135c379546d388c51674889067e70cb370a6c890d8876e0255a62 | frappe_appointment.tests.doctype.test_appointment_group_availability; frappe_appointment.tests.overrides.test_event_permissions; frappe_appointment.tests.overrides.test_leave_application_override | 17829196163 |

Recommendation: prioritize Frappoint as the prospective operational service/resource booking engine based on its domain and demonstrated baseline compatibility. Appointment is a separate prospective meeting/calendar capability; defer adoption until overlap and governance are resolved. Neither suite verifies all ProInspect-specific concurrent booking, travel, Perth time zone, guest access, contractor and provider requirements. PropMS remains source-only and Suite remains blocked by dependency conflict. No final weighted scores or adoption claims.
