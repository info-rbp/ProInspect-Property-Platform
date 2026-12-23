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
