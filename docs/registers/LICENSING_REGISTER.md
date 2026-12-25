# Licensing register

Status: **owner accepted the observed software licences for intended use on 2026-12-25 and removed the separate Phase 1 licensing review gate.** Preserve each upstream licence text and notice and do not assert independent legal certification. This decision does not change licence terms, confer distribution rights, or waive operational privacy, data residency, accounting or signing requirements. See [owner-directed scope](../implementation/phase1-owner-revised-scope.md).

Observed on 2026-12-23 via public GitHub repository metadata (license API) and direct public `LICENSE` files where noted. These facts are not legal advice and do not replace upstream licence texts.

| Component | Candidate version/ref | Upstream source | Observed licence metadata | Review status |
| --- | --- | --- | --- | --- |
| Frappe Framework | 16.68.0 (`1e59ebb...`) | github.com/frappe/frappe | MIT | Recorded; review obligations with custom app/derivatives |
| ERPNext | 16.64.0 (`d227589...`) | github.com/frappe/erpnext | GPL-3.0 | Recorded; owner accepted intended use, retain notices |
| HRMS | 16.61.0 (`89e50d1...`) | github.com/frappe/hrms | GPL-3.0 | Recorded; owner accepted intended use, retain notices |
| CRM | 16.10.0 (`3f710ff...`) | github.com/frappe/crm | AGPL-3.0 | Recorded; owner accepted intended use, retain notices |
| Telephony | 0.0.1 (`ce3eed5...`, `develop` pinned by SHA) | github.com/frappe/telephony | AGPL-3.0 | Recorded; owner accepted intended use, retain notices |
| Helpdesk | 16.3.0 (`937f42f...`) | github.com/frappe/helpdesk | AGPL-3.0 | Recorded; owner accepted intended use, retain notices |
| Insights | 3.52.2 (`92b117a...`) | github.com/frappe/insights | AGPL-3.0 | Recorded; owner accepted intended use, retain notices |
| Flow (`frappe-flow`) | 0.1.31 from Frappe `flow/harness` | github.com/frappe/frappe | MIT (same repository metadata) | Recorded; verify packaged subtree notices on build acceptance |
| frappe_docker build recipe | `fb59606e...` | github.com/frappe/frappe_docker | MIT | Recorded |
| ProInspect Connect | 0.1.0 (built, published and installed in corrected disposable candidate run 51741970723) | This repository (`app_license = "Proprietary"` in hooks) | Proprietary declaration; repository visibility/licence terms unresolved | Owner accepted intended use, proprietary declaration retained |
| Wiki | 3.7.0 | github.com/frappe/wiki | MIT | Recorded; owner accepted intended use, retain notices |
| Payments | 16.0.2 | github.com/frappe/payments | MIT | Recorded; owner accepted intended use, retain notices |
| Learning | 16.8.0 | github.com/frappe/lms | AGPL-3.0 | Owner accepted intended use |
| Australian Localisation | 16.3.4 | github.com/Arus-Info/ERPNext-Australian-Localisation | GPL-3.0 | Owner accepted intended use; local patch |
| Builder | 1.40.1 | github.com/frappe/builder | MIT | Recorded; publishing choice pending |
| DocStudio | 1.0.1 | github.com/Inderajeet/docstudio | MIT | Pinned and scoped DOCX/save/permission tests passed in run 51741970723; owner accepted intended use, retain notices |
| Doc Intelligence | 1.0.0 | github.com/aravindsprint/doc_intelligence | MIT | Pinned; restricted read/deny candidate tests passed 51741970723; security and provider gates pending |
| PropMS | 16.50.3 (e5200c70...) | github.com/Aakvatech-Limited/PropMS | Conflicting: hooks MIT, LICENSE GPL, GitHub API NOASSERTION (recorded) | Owner reviewed and accepts intended use as-is; preserve text and notices |
| Frappoint | 0.0.1 (13fb43ad...) | github.com/navariltd/frappoint | AGPL-3.0 | Owner accepted intended use; retain obligations/notices |
| Frappe Appointment | 1.3.5 (20b8a2a...) | github.com/rtCamp/frappe-appointment | AGPL-3.0 | Owner accepted intended use; retain obligations/notices |
| Frappe Suite | 0.1.0 (ed8b1a7...) | github.com/frappe/suite | AGPL-3.0 | Owner accepted intended use; independent runtime, retain obligations/notices |
| Documenso | v2.23.1 | github.com/documenso/documenso | AGPL-3.0 (LICENSE file observed: GNU AGPL v3) | **Validation required (ADR-013)**: self-hosted edition capabilities, API/webhook terms, signing/legal requirements |
| Keycloak | 26.8.4 | github.com/keycloak/keycloak | Apache-2.0 (LICENSE file observed) | Recorded; review notices/use terms |
| MariaDB Server | pinned digest from `mariadb:11.8` mapping | github.com/MariaDB/server | GPL-2.0 | Recorded; review distribution obligations |
| PostgreSQL | pinned digest from `postgres:17` mapping | github.com/postgres/postgres | GitHub API reports `NOASSERTION` ("Other") | Review official PostgreSQL License text before distribution |
| Redis | pinned digest from `redis:8.6-alpine` mapping | github.com/redis/redis | GitHub API reports `NOASSERTION` ("Other") | Review official Redis licence terms for 8.6 before distribution; do not assume a single licence |
| Mailpit | pinned digest from `axllent/mailpit:latest` mapping | github.com/axllent/mailpit | MIT | Recorded |
| cloudflared | pinned digest from `cloudflare/cloudflared:latest` mapping | github.com/cloudflare/cloudflared | Apache-2.0 | Recorded; review Cloudflare terms separately |
| Node/npm tooling (root/core) | lockfile pins including `cf` 1.3.0, Vite 8.4.5, Cloudflare Vite plugin 2.0.1 | npm registry | Individual dependency licences not enumerated here | Review licence inventory before distribution |
| Python distributions | 269 observed ARM64 pins in `python.lock` | PyPI/upstreams | Individual licences not enumerated here | Review licence inventory before distribution |
| GitHub Actions | pinned SHAs (`checkout`, `setup-node`, `upload-artifact`) | github.com/actions | Individual dependency licences not audited here | Review before workflow changes |

## Preserved obligations and separate operational requirements

- **Documenso (ADR-013):** self-hosted edition functionality, API/webhook usage and electronical signing/legal execution requirements are unvalidated. No production certificate or real signing flow is enabled.
- **Legal/compliance (ADR-016):** Australian privacy, data residency, trust accounting and property/tenancy legal requirements remain unvalidated. No real customer data is present or permitted in the development environment.
- **Repository/public visibility (ADR-007):** public repository content must remain limited to approved publication-safe technical material, no private business requirements, secrets, customer data or licensed third-party assets.
- **Custom ProInspect code:** no distribution licence is granted merely by publication; owner accepts current intended use, not a change to the proprietary declaration or repository visibility.
- **Attribution/notices:** upstream copyright/licence notices must be preserved in images and distributions; build acceptance should record licence inventory evidence.

No paid services, subscriptions, certificate authorities or commercial licences were purchased or authorised during Phase 1.

The owner acceptance resolves the Phase 1 software licensing decision only. Upstream metadata remains evidence, including inconsistent metadata; it is not a legal opinion. Preserve all notices and record future changes in licence terms.
