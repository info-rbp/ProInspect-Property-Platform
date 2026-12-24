"""Neutralise erpnext_australian_localisation overrides/company.py.

The upstream localisation binds Company doc events and runs company setup
during bench init, which would mutate existing ProInspect company records.
This patch replaces the module with inert no-op stubs that keep the import
surface used by install.py, patches/update_reporting_methods_in_bas_report.py
and hooks.py intact.
"""
import sys
from pathlib import Path

BENCH = Path(sys.argv[1]) if len(sys.argv) == 2 else Path("/home/frappe/frappe-bench")

TARGET = BENCH / "apps/erpnext_australian_localisation/overrides/company.py"

STUB = '''"""Inert stub installed by the ProInspect patch set.

ProInspect manages company and localisation records itself; the upstream
company setup hooks are disabled on purpose.
"""


def create_simpler_bas_report_setup(company, chart_of_accounts):
    """No-op: Simpler BAS Report Setup is not created by ProInspect."""
    return None


def initial_company_setup():
    """No-op: initial company setup is not run by ProInspect."""
    return None


def after_insert(doc, event=None):
    """No-op: Company doc events are not bound to upstream behaviour."""
    return None


def on_update(doc, event=None):
    """No-op: Company doc events are not bound to upstream behaviour."""
    return None


def update_aulocalisation_settings(company):
    """No-op: AU localisation settings are not mutated by ProInspect."""
    return None
'''

MARKER = "Inert stub installed by the ProInspect patch set"


def patch():
    if not TARGET.is_file():
        raise SystemExit("Target not found: " + str(TARGET))
    source = TARGET.read_text()
    if MARKER in source:
        print("Already patched")
        return
    TARGET.write_text(STUB)
    print("Patched " + str(TARGET))


if __name__ == "__main__":
    patch()
