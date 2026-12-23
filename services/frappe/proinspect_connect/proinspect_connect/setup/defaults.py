"""Install/migration seed helpers. All feature flags remain disabled."""
from __future__ import annotations

from proinspect_connect.core.feature_flags import DEFAULT_FEATURE_FLAGS


def ensure_default_flags() -> int:
    import frappe

    if not frappe.db.exists("DocType", "PI Feature Flag"):
        return 0
    created = 0
    for entry in DEFAULT_FEATURE_FLAGS:
        if not frappe.db.exists("PI Feature Flag", entry["key"]):
            doc = frappe.get_doc({
                "doctype": "PI Feature Flag",
                "flag_key": entry["key"],
                "enabled": 0,
                "description": entry["description"],
            })
            doc.insert(ignore_permissions=True)
            created += 1
    return created
