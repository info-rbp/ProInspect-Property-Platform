"""Versioned ProInspect Connect API. Technical endpoints only; all flags default off."""
from __future__ import annotations

import frappe

from proinspect_connect.core.contracts import resolve_request_id, success_envelope
from proinspect_connect.core.feature_flags import default_flag_map


def _request_id() -> str:
    incoming = None
    try:
        incoming = frappe.get_request_header("X-Request-Id")
    except Exception:
        incoming = None
    return resolve_request_id(incoming)


@frappe.whitelist(allow_guest=True)
def health() -> dict:
    """Liveness response with no tenant, credential or integration detail."""
    return success_envelope({
        "application": "ProInspect Connect",
        "status": "ok",
        "apiVersion": "v1",
        "businessFeaturesEnabled": False,
        "integrations": "not-configured",
    }, _request_id())


@frappe.whitelist()
def capabilities() -> dict:
    """Return only known technical flags. A missing or disabled record is false."""
    stored = frappe.get_all("PI Feature Flag", fields=["flag_key", "enabled"])
    known = default_flag_map()
    for record in stored:
        key = record.get("flag_key")
        if key in known:
            known[str(key)] = record.get("enabled") in (1, True)
    return success_envelope({"flags": known}, _request_id())


@frappe.whitelist(methods=["GET"])
def specification(document_id: str) -> dict:
    """Read only a current Internal snapshot for an explicitly scoped identity."""
    from proinspect_connect.core.document_control import (
        DocumentControlError, reader_authorised, require_current_spec, SPECIFICATION_ID_PATTERN,
    )
    from frappe.utils import today

    user = frappe.session.user
    if (not reader_authorised(user, frappe.get_roles(user),
                              frappe.conf.get("proinspect_spec_reader_scopes"), document_id)
            or not frappe.db.get_value("PI Feature Flag", "specifications.read", "enabled")):
        frappe.throw("Specification unavailable.", frappe.PermissionError)
    # No generic DocType grants to the service role; this explicit allowlist is the boundary.
    key = "specification_id" if SPECIFICATION_ID_PATTERN.fullmatch(document_id) else "document_id"
    rows = frappe.get_all("PI Controlled Document", filters={key: document_id, "status": "Published"}, pluck="name", limit=2)
    try:
        if len(rows) != 1:
            raise DocumentControlError("No unique current specification.")
        record = frappe.get_doc("PI Controlled Document", rows[0])
        if record.get(key) != document_id or not record.approved_snapshot:
            raise DocumentControlError("Missing snapshot.")
        snapshot = frappe.get_doc("PI Specification Snapshot", record.approved_snapshot)
        content = require_current_spec(record.as_dict(), snapshot.as_dict(), today())
    except (DocumentControlError, frappe.DoesNotExistError):
        frappe.throw("Specification unavailable.", frappe.PermissionError)
    frappe.local.response_headers["Cache-Control"] = "no-store"
    return success_envelope({"documentId": record.document_id, "specificationId": record.specification_id, "version": record.version,
                             "contentSha256": record.content_sha256, "markdown": content,
                             "status": "Published"}, _request_id())
