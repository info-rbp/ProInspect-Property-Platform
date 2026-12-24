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


def find_target():
    """Locate the upstream erpnext_australian_localisation overrides/company.py.

    The app repository is cloned into apps/erpnext_australian_localisation,
    so the Python package (and the overrides/company.py module imported by
    install.py and hooks.py) lives under the package directory.
    """
    candidates = [
        BENCH / "apps/erpnext_australian_localisation/overrides/company.py",
        BENCH
        / "apps/erpnext_australian_localisation/erpnext_australian_localisation/overrides/company.py",
    ]
    for candidate in candidates:
        if candidate.is_file():
            return candidate
    root = BENCH / "apps/erpnext_australian_localisation"
    if root.is_dir():
        for candidate in sorted(root.rglob("overrides/company.py")):
            return candidate
    return None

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
    target = find_target()
    if target is None:
        raise SystemExit("Target not found: " + str(BENCH / "apps/erpnext_australian_localisation"))
    source = target.read_text()
    if MARKER in source:
        print("Already patched")
        return
    target.write_text(STUB)
    print("Patched " + str(target))


if __name__ == "__main__":
    patch()
