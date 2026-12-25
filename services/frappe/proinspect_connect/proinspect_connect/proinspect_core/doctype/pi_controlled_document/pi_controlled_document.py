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
    content_digest,
    require_snapshot,
    plan_supersession,
    validate_new_record,
    validate_specification_id,
    validate_specification_family,
    validate_server_fields,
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
        actor = frappe.session.user
        roles = frappe.get_roles(actor)
        configured_owner = frappe.conf.get("proinspect_single_owner_approver")
        self._transition = None
        self._supersedes = []

        duplicate = frappe.db.exists(
            DOCTYPE, {"document_id": self.document_id, "version": self.version, "name": ["!=", self.name or ""]}
        )
        if duplicate:
            raise DocumentControlError("This document ID and version already exist.")

        validate_specification_id(after)
        related = frappe.get_all(DOCTYPE, filters={"document_id": self.document_id, "name": ["!=", self.name or ""]},
                                 fields=["document_id", "specification_id"])
        if self.specification_id:
            related += frappe.get_all(DOCTYPE, filters={"specification_id": self.specification_id,
                                                        "name": ["!=", self.name or ""]},
                                      fields=["document_id", "specification_id"])
        validate_specification_family(after, related)
        before = None if self.is_new() else self.get_doc_before_save()
        if before is None:
            validate_new_record(after, configured_owner, actor, roles)
            validate_server_fields({}, after)
        else:
            before_dict = before.as_dict()
            validate_update(before_dict, after)
            validate_server_fields(before_dict, after)
            if before.document_owner != self.document_owner or before.approver != self.approver:
                raise DocumentControlError("Document owner and designated approver are immutable for a revision.")
            if before.status != self.status:
                # Authority is checked against the stored document owner, not any edited owner value.
                record = {**after, "status": before.status, "document_owner": before.document_owner}
                authorise_transition(record, self.status, actor, roles, configured_owner)
                self._transition = (before.status, self.status)
                if self.status == APPROVED:
                    # Wiki 3 uses Wiki Document; legacy Wiki Page is deprecated.
                    page = self._wiki_source()
                    digest = content_digest(page.content)
                    snapshot = frappe.get_doc({
                        "doctype": "PI Specification Snapshot", "document_id": self.document_id,
                        "version": self.version, "wiki_page_ref": page.name,
                        "specification_id": self.specification_id,
                        "content_sha256": digest, "content": page.content,
                    }).insert(ignore_permissions=True)
                    self.approved_snapshot = snapshot.name
                    self.content_sha256 = digest
                    self.approved_by = actor
                    self.approval_mode = "Single Owner" if actor == self.document_owner else "Independent"
                    self.approved_at = now_datetime()
                elif before.status == APPROVED and self.status == DRAFT:
                    self.approved_by = None
                    self.approved_at = None
                    self.approval_evidence_ref = None
                    self.approval_reason = None
                    self.approval_mode = None
                    self.approved_snapshot = None
                    self.content_sha256 = None

        if self.status == PUBLISHED:
            snapshot = frappe.get_doc("PI Specification Snapshot", self.approved_snapshot)
            require_snapshot(self.as_dict(), snapshot.as_dict())
            # Publication must not bless edits made after the approval snapshot.
            if self._transition and content_digest(self._wiki_source().content) != self.content_sha256:
                raise DocumentControlError("Wiki content changed after approval; request a new review.")
            others = frappe.get_all(
                DOCTYPE,
                filters={"document_id": self.document_id, "name": ["!=", self.name or ""]},
                fields=["name", "document_id", "version", "status", "superseded_by"],
            )
            self._supersedes = plan_supersession(after, others)

    def _wiki_source(self):
        if not self.wiki_page_ref or not frappe.db.exists("Wiki Document", self.wiki_page_ref):
            raise DocumentControlError("An exact Wiki Document record is required.")
        page = frappe.get_doc("Wiki Document", self.wiki_page_ref)
        page.check_permission("read")
        page.check_space_access("read")
        space = page.get_space_name()
        # Reject orphan and broadly accessible Wiki spaces for controlled documents.
        roles = frappe.get_all("Wiki Space Role", filters={"parent": space, "parenttype": "Wiki Space"}, pluck="role") if space else []
        if not roles or {"Guest", "All"}.intersection(roles) or page.is_group or page.is_external_link:
            raise DocumentControlError("A restricted Wiki space and leaf document are required.")
        return page

    def on_trash(self):
        frappe.throw("Controlled document revisions cannot be deleted.")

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
                "specification_id": self.specification_id,
                "approval_mode": self.approval_mode,
                "approval_evidence_ref": self.approval_evidence_ref,
                "approval_reason": self.approval_reason,
                "from_status": previous,
                "to_status": target,
                "superseded": self._supersedes,
                "content_sha256": self.content_sha256,
                "snapshot": self.approved_snapshot,
            })),
            "occurred_at": now_datetime(),
        }).insert(ignore_permissions=True)
