import frappe
from frappe.model.document import Document
from proinspect_connect.core.document_control import content_digest


class PISpecificationSnapshot(Document):
    def validate(self):
        if not self.is_new() or content_digest(self.content) != self.content_sha256:
            frappe.throw("Specification snapshots are immutable and must match their checksum.")

    def on_trash(self):
        frappe.throw("Specification snapshots cannot be deleted.")
