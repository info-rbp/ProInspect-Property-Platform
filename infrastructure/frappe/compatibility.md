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
