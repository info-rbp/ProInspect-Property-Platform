# ProInspect development governance

## Scope and authority
- This is the single clean-slate ProInspect-owned repository. Do not import legacy code, schemas, configurations, business definitions or records without explicit approval and review.
- Follow docs/architecture/DECISIONS.md. Approved technical choices are distinct from proposed choices. Business requirements must be explicitly approved before implementation. Never infer services, prices, subscriptions, contractual terms, user relationships or operational workflows.
- Private business requirements belong outside this public repository. Store only approved, publication-safe technical references and non-sensitive requirement identifiers. The existing private business source of truth is reference material until revalidated.
- Work in small, tested commits. Direct commits to main are authorised by the owner; pull requests are optional. Preserve existing work, run applicable checks, and do not introduce known failing changes. Use the single development environment and test-prefixed hostnames. Do not provision billable resources, change existing live DNS or change repository visibility without explicit authorisation.

## Architecture
- Seven application modules consume one ProInspect Core API. Do not create separate authoritative business databases or authentication systems for each portal.
- Cloudflare Free is the selected edge platform. D1 and R2 are the planned platform database and file store. Do not assume all products are available within the free allowance.
- Keycloak is the selected identity provider; ERPNext is the accounting authority; Documenso is the selected signature platform. Use native Frappe functionality before implementing custom equivalents.
- Frappe, Keycloak and Documenso require supported persistent runtime infrastructure. Do not substitute D1 for MariaDB or PostgreSQL, or deploy stateful software as an ordinary Worker.
- Maintain one owner for each record. Integrate through narrowly scoped, authenticated APIs, not direct cross-database writes. Document compatibility, version pins, upgrade procedures and licensing before installing upstream apps.
- Enforce object-level authorisation server-side. Feature flags default to off. No fake successful authentication or integration status in the development application.
- Keep secret values, private configuration, customer data, signing certificates and backups out of Git, logs and fixtures. Use synthetic data only; no live customer records or financial transactions.

## Definition of done
- Requirement and scope documented; relevant decisions approved.
- Code, tests, interfaces and migration implications reviewed.
- npm test passes for the foundation; add relevant build, type, integration and security checks as components are introduced.
- Report actual test evidence; never claim provisioning, installation or deployment without verification.
- Update documentation and acceptance evidence. Mark blocked items explicitly.
