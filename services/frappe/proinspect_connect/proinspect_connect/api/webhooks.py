"""Verified inbound webhook endpoints. Raw payloads are never stored or logged."""
from __future__ import annotations

import hashlib

import frappe

from proinspect_connect.adapters.documenso import parse_webhook_v1, verify_webhook_v1


@frappe.whitelist(allow_guest=True, methods=["POST"])
def documenso() -> dict:
    """Receive Documenso v1 events authenticated with X-Documenso-Secret.

    Configure the shared secret in private site configuration as
    ``proinspect_documenso_webhook_secret``. Only event deduplication metadata is
    persisted. Unknown events are acknowledged and ignored.
    """
    raw_body = frappe.request.get_data(as_text=True)
    if len(raw_body.encode("utf-8")) > 262_144:
        frappe.local.response["http_status_code"] = 413
        frappe.throw("Webhook payload too large", frappe.ValidationError)

    expected = frappe.conf.get("proinspect_documenso_webhook_secret")
    provided = frappe.get_request_header("X-Documenso-Secret")
    if not verify_webhook_v1(expected_secret=expected, provided_secret=provided):
        frappe.local.response["http_status_code"] = 401
        frappe.throw("Unauthorized webhook", frappe.AuthenticationError)

    try:
        event = parse_webhook_v1(raw_body)
    except ValueError:
        frappe.local.response["http_status_code"] = 400
        frappe.throw("Invalid webhook payload", frappe.ValidationError)

    if event.ignored:
        return {"received": True, "ignored": True}

    if frappe.db.exists("PI Webhook Event", event.event_id):
        return {"received": True, "duplicate": True}

    doc = frappe.get_doc({
        "doctype": "PI Webhook Event",
        "event_id": event.event_id,
        "provider": event.provider,
        "event_type": event.event_type,
        "envelope_ref": event.envelope_ref,
        "payload_sha256": hashlib.sha256(raw_body.encode("utf-8")).hexdigest(),
        "status": "received",
        "received_at": frappe.utils.now_datetime(),
    })
    doc.insert(ignore_permissions=True)
    return {"received": True}
