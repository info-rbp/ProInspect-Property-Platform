from __future__ import annotations

import json

import frappe
from frappe.model.document import Document
from frappe.utils import now_datetime

from proinspect_connect.core.contracts import redact, resolve_request_id
from proinspect_connect.core.document_control import (
    APPROVED,
    DRAFT,
    PUBLISHED,
    SUPERSEDED,
    DocumentControlError,
    authorise_transition,
    plan_supersession,
    validate_new_record,
    validate_update,
)

DOCTYPE = "PI Controlled Document"


class PIControlledDocument(Document):
    def validate(self):
        try:
            self._validate_rules()
        except DocumentControlError as exc:
            frappe.throw(str(exc), title="Controlled document rule")

    def _validate_rules(self):
        after = self.as_dict()
        roles = frappe.get_roles(frappe.session.user)
        self._transition = None
        self._supersedes = []

        duplicate = frappe.db.exists(
            DOCTYPE, {"document_id": self.document_id, "version": self.version, "name": ["!=", self.name or ""]}
        )
        if duplicate:
            raise DocumentControlError("This document ID and version already exist.")

        before = None if self.is_new() else self.get_doc_before_save()
        if before is None:
            validate_new_record(after)
        else:
            before_dict = before.as_dict()
            validate_update(before_dict, after)
            if before.status != self.status:
                # Authority is checked against the stored document owner, not any edited owner value.
                record = {**after, "status": before.status, "document_owner": before.document_owner}
                authorise_transition(record, self.status, frappe.session.user, roles)
                self._transition = (before.status, self.status)
                if self.status == APPROVED:
                    self.approved_by = frappe.session.user
                    self.approved_at = now_datetime()
                elif before.status == APPROVED and self.status == DRAFT:
                    self.approved_by = None
                    self.approved_at = None
                    self.approval_evidence_ref = None

        if self.status == PUBLISHED:
            others = frappe.get_all(
                DOCTYPE,
                filters={"document_id": self.document_id, "name": ["!=", self.name or ""]},
                fields=["name", "document_id", "version", "status", "superseded_by"],
            )
            self._supersedes = plan_supersession(after, others)

    def on_update(self):
        for name in self._supersedes:
            frappe.db.set_value(DOCTYPE, name, {"status": SUPERSEDED, "superseded_by": self.name})
        if self._transition:
            self._write_audit(*self._transition)

    def _write_audit(self, previous: str, target: str):
        frappe.get_doc({
            "doctype": "PI Audit Event",
            "event_type": "document.transition",
            "actor_ref": frappe.session.user,
            "resource_type": DOCTYPE,
            "resource_id": self.name,
            "request_id": resolve_request_id(None, generator=lambda: "req_" + frappe.generate_hash(length=32)),
            "outcome": "allowed",
            "metadata_json": json.dumps(redact({
                "document_id": self.document_id,
                "version": self.version,
                "from_status": previous,
                "to_status": target,
                "superseded": self._supersedes,
            })),
            "occurred_at": now_datetime(),
        }).insert(ignore_permissions=True)
