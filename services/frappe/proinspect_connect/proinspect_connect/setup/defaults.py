"""Install/migration seed helpers. All feature flags remain disabled."""
from __future__ import annotations

from proinspect_connect.core.document_control import DOCUMENT_ROLES, SPEC_READER_ROLE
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


def ensure_document_roles() -> int:
    """Create the controlled-document roles. Roles grant no access until assigned to users."""
    import frappe

    created = 0
    for role in (*DOCUMENT_ROLES, SPEC_READER_ROLE):
        if not frappe.db.exists("Role", role):
            frappe.get_doc({"doctype": "Role", "role_name": role, "desk_access": int(role != SPEC_READER_ROLE)}).insert(ignore_permissions=True)
            created += 1
    return created
