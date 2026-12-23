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
