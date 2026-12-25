# Frappe compatibility register

## COMP-001 — Helpdesk email rendering import

Affected components:

- Frappe Framework v16
- Frappe Helpdesk v16
- Helpdesk Studio customer portal

Observed issue:

Helpdesk imports applyCssToIframe from the Framework
ActivityTimeline utils module.

The function was observed in the separate emailCss module
in the installed Framework revision.

Mitigation:

Apply patches/fix_helpdesk_email_import.py before asset
compilation.

Validation status:

The patch was successfully applied during the local build.
Complete Helpdesk compilation and runtime functionality
remain subject to verification.

## BUILD-001 — Local Docker memory exhaustion

Observed error:

ResourceExhausted: cannot allocate memory

The local Docker environment had 4 GB RAM allocated.

The build progressed through Bench initialisation and
multiple application asset compilations before failing
during Helpdesk Desk asset rendering.

Mitigation:

Move compilation to a native GitHub-hosted ARM64 runner
and compile application assets in separate Docker layers.

Validation status:

Pending successful remote build.

## COMP-002 — Helpdesk Telephony dependency

Affected component:

Frappe Helpdesk v16.3.0

Observed error:

ModuleNotFoundError: No module named 'telephony'

Root cause:

Helpdesk requires the separate Frappe Telephony application.

Resolution:

Include https://github.com/frappe/telephony using the
develop branch in the Docker application manifest.

Compile and verify Telephony before installing Helpdesk
on the Frappe site.

External telephone provider configuration is not required
for the initial installation.

References:

https://github.com/frappe/helpdesk/issues/4232
https://github.com/frappe/telephony

Validation status:

Pending remote image rebuild and site installation.

## COMP-003 — Helpdesk duplicate Tag.color field

Observed error:

A field with the name color already exists in Tag.

Root cause:

Frappe Framework version-16 provides Tag.color as a
standard Select field. Helpdesk attempts to create
an equivalent custom field during its after_install hook.

Resolution:

Apply patches/fix_helpdesk_tag_color.py.

The patch preserves the standard Framework field,
checks field compatibility and excludes only the
redundant Helpdesk custom field declaration.

No existing database fields or records are deleted.

Upstream references:

https://github.com/frappe/frappe/blob/version-16/frappe/desk/doctype/tag/tag.json
https://github.com/frappe/helpdesk/blob/version-16/helpdesk/setup/install.py

Validation:

Local installation and permanent image deployment
must be verified before closing this compatibility issue.

## Phase 1 candidate on 2026-12-23

| Constraint | Mitigation and acceptance evidence required |
| --- | --- |
| Missing ps in the final Debian image | Install procps before returning to frappe. Require ps and Flow versions in build and runtime probes. |
| Stale daemon PID across PID namespaces | The upstream serve command calls _stop before _prepare. Take an inherited exclusive flock in the dedicated volume, check ownership and type, refuse an answering listener, then unlink only stale managed files. Never signal a foreign PID. Unknown state requires manual investigation. |
| Socket isolated in the backend layer | Share flow-runtime between Flow, backend, scheduler and both queue services. Use the same image user (observed UID 1000, GID 0), directory mode 0700 and upstream restrictive socket. Keep sessions and extensions in sites. |
| Duplicate lifecycle ownership | Configurator persists supervisor mode before site hooks. Docker runs one foreground bench flow-server serve with restart unless-stopped. No host PID, privileged container, public port or self-managed fallback. Health failures alone do not restart a hung process. |
| Callback and Redis | Internal backend:8000 with X-Frappe-Site-Name supplied by the tenant template. Queue Redis carries harness events. Disposable tests check auth rejection, authenticated validation and a synthetic event. |
| Helpdesk and Telephony | Install Telephony before Helpdesk. Apply both patches twice. Check standard Select options, missing and duplicate metadata, defaults and compiled email module. Retain both patches until a replacement passes acceptance. |
| MariaDB | Keep utf8mb4, utf8mb4_unicode_ci, skip-character-set-client-handshake and innodb-snapshot-isolation=OFF in the shared definition reused by CI. |

These mitigations await ARM64 acceptance. Historical verification remains in verified-build.json.


## COMP-004 — DocStudio v1.0.1 rich-text CSS sanitisation

Run 51733095245 installed the full 15-app candidate but rejected publication at the pinned DocStudio CSS regression. Frappe v16 uses nh3 0.3.8, which normalizes inline style whitespace and encodes quotes before the upstream regex processes the serialized HTML. The patch `patches/harden_docstudio_html.py` replaces that regex with a strict text-formatting allowlist and decoded CSS declaration validation. It validates exact input and output hashes and applies idempotently; no remote resource-bearing attributes are admitted. The original regression checks the semantically identical color instead of serialization whitespace, and a second regression tests external URLs, event attributes, unsafe class and style handling. Pinned-dependency isolated tests passed locally; candidate site acceptance is required.
