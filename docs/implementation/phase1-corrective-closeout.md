# Corrective Phase 1 closeout

Baseline: `3dcde0f`, 24 December 2026. Historical accepted Cloudflare and 13-app immutable digest are preserved. No protected promotion, paid resources, local Docker restart, live data, or DNS changes are authorized by this patch. The corrective branch is not evidence of acceptance.

## Candidate inputs and evidence
- DocStudio `v1.0.1` commit `cae9c6aefcb66ca148cb7cfc624c0d43bead9886`: checked exact upstream source; Python dependency `python-docx>=1.1.0` satisfied by the existing `1.2.0` pin. Shared lock now includes it; 15 intended site apps with Doc Intelligence; all 15 installed in disposable run 51733095245 but candidate failed subsequent acceptance and was not published.
- Wiki v3.7 uses `Wiki Document` (legacy `Wiki Page` rejects validation). New immutable approved snapshot plus digest, restricted space gate, explicit read-only per-document service scope and disabled-by-default API. New synthetic disposable test and restore checksum test wired into CI. Local rule tests passed; actual Frappe test not yet executed. Existing approval separation retained; single-owner policy and SOT numbering await owner decision.
- DocStudio upstream DOCX export/save/permission tests wired into disposable site CI only. No approved real business template or signing activity.
- Doc Intelligence 1.0.0 now pinned at `7cbdee5ed479a42d39191006493494aeba46de2d`, with `anthropic==0.75.0` and `docstring-parser==0.17.0` verified from wheel dependency metadata. Applied exact-input/idempotent fail-closed security patch to a local copy. Provider operations, all writes/uploads and business record creation are disabled; optional read-only owner-scoped endpoints default off. Two upstream tracked `.rdb` files are removed without inspection before image packaging. Added synthetic site tests for owner-only list/detail/count, direct ACL, denied writes and provider calls. Actual candidate runtime and further processing review pending; do not claim provider or full application acceptance.

## Acceptance test schedule (not executed unless backed by a distinct result)

| Component | Required evidence beyond generic installation |
|---|---|
| Frappe Framework | login/roles, object-level permission denial, migration/idempotency, queues, restore |
| ERPNext | synthetic company and ledger baseline, permissions, no actual payment |
| HRMS | synthetic worker and leave permissions/time zones |
| CRM | synthetic lead isolation, roles and routes |
| Telephony | disabled provider fails closed, no real call |
| Helpdesk | synthetic ticket default, role isolation, state transitions |
| Insights | synthetic report datasource/row isolation, routes |
| ProInspect Connect | health/flags, idempotency, webhook and scoped spec retrieval, negative cases |
| Wiki | real roles, private space, immutable snapshot/modified source, checksum restore, no guest/wrong-ID access, search/attachment/cache isolation |
| Payments | mock signature, idempotency, amount/currency, refund/reconciliation; Stripe sandbox separate |
| Learning | synthetic courses, lessons, enrolment/completion, certificate/access denial; business accreditation policy separate |
| Australian Localisation | fresh synthetic AU company, repeated hook/idempotency, preserve existing settings, accounting compliance separate |
| Builder | synthetic draft/edit/preview, publishing denied outside allowed boundary, permissions |
| DocStudio | preview/edit, DOCX ZIP/text, negative read/write, stale and submitted record handling, private attachments, no signing |
| Doc Intelligence | deny cross-owner record/list/stats/attachments, deny unsigned provider requests and unauthorized writes, synthetic extraction only with approved test setup |
| Flow (supporting) | worker/scheduler/callback auth, Redis jobs/restart |

## Explicit open decisions and gates
- OB-22 partially complete; targeted per-app test results mapped to exact run/step and restore evidence rather than inferred from a generic install.
- OB-28 Doc Intelligence read-only quarantine patch and denial tests wired; provider/write/processing enablement remains a separate security and owner gate; no real data or provider enabled.
- OB-30–33 independent evaluation: PropMS licensing/source data model, Frappoint booking/guest/conflict/travel and time zone tests, Appointment calendar/leave/override isolation and comparison, Suite incompatible dependency and separate architecture. No adoption to shared image without approval.
- OB-14, OB-25–27 license/finance/accreditation/publishing scope; legal compliance not certified.
- OB-03–05, OB-08/09/11/12/15/17/20/23/24/34 persistent infrastructure, security, provider sandbox, backup and monitoring and protected promotion require explicit resources/owner decisions. Keep Google Drive authoritative until persistent Wiki is verified.

No change is complete until a clean immutable candidate passes the exact acceptance tests and the register distinguishes technical verification, legal/owner deferral and persistent runtime status.

## Added evaluation and app-specific gates

The separate [evaluation closeout](phase1-evaluation-closeout.md) records source-level findings and isolated workflows; no evaluation app is in the shared lock. Additional CI invokes pinned Payments Stripe failure-redirect, Learning lesson-locking and Builder render/publish tests, and tests AU localisation hook idempotence on the disposable site. None count as passed until the workflow result is recorded. These cover only the named scenarios; app-specific access, compliance, provider and long-running verification stay open.


## First 15-app candidate result and corrective action — 25 December 2026

[Run 51733095245](https://github.com/info-rbp/ProInspect-Property-Platform/actions/runs/51733095245) at cf065db5dbcc0dd3c7fb2d79577756bd3b521522 built and verified ARM64, installed the full shared set (including DocStudio and Doc Intelligence), migrated, verified the initial backup and passed site health. Its local image ID was sha256:08bfb305b0e5386405c37014e6ef0a6fe0fb6c70b74739d9c3161f0168f0657d, **not a published registry digest**. The job recorded SPECIFICATION_ACCEPTANCE and DOC_INTELLIGENCE_ACCEPTANCE, and TARGETED_ACCEPTANCE for the Payments Stripe Settings, LMS lesson locking and selected Builder render/publish tests. The DocStudio upstream DOCX test suite failed at test_clean_html_strips_external_css, line 165. AU checks, final restore/approved-content checksum and immutable publication were not reached. Protected acceptance/promotion were skipped; prior 13-app registry image is unchanged. Artifact 17830050687.

Reproduced nh3 0.3.8 compact CSS serialization using the pinned dependency, and identified the unsafe serialized-HTML CSS regex. The exact-source DocStudio patch restricts rich-text tags, attributes and allowed CSS properties/values to formatting only (no resource links, scripts, style blocks, event attributes or external CSS). The upstream regression now asserts the same safe color declaration independently of whitespace and includes an additional malicious resource/attribute regression. Both sanitisation tests passed against the patched pinned source and nh3 locally; full disposable acceptance remains pending a new candidate build. No test was skipped, and the previous failed image was not published.
