"""Synthetic site acceptance, deliberately limited to the disposable CI site."""
from __future__ import annotations


def run():
    import frappe
    from frappe.utils import today
    from proinspect_connect.api.v1 import specification
    from proinspect_connect.core.document_control import content_digest

    if frappe.local.site != "test-ci.localhost":
        raise RuntimeError("Disposable acceptance site only")
    author = "pi-author@example.test"
    approver = "pi-approver@example.test"
    reader = "pi-reader@example.test"
    spec_id = "PI-01-9999"
    approved = "# Synthetic specification\nApproved content only."

    def ensure(ok, label):
        if not ok:
            raise AssertionError(label)

    def denied(call):
        try:
            call()
        except frappe.PermissionError:
            return
        raise AssertionError("Expected permission denial")

    frappe.set_user("Administrator")
    for email, roles in ((author, ["PI Document Author"]),
                         (approver, ["PI Document Approver", "Wiki User"]),
                         (reader, ["PI Specification Reader"])):
        user = frappe.get_doc(dict(doctype="User", email=email, first_name="Synthetic CI",
                                   send_welcome_email=0, user_type="System User" )).insert()
        user.add_roles(*roles)
    space = frappe.get_doc(dict(doctype="Wiki Space", space_name="Synthetic CI Controlled Space",
                                route="pi-ci-controlled", roles=[dict(role="PI Document Approver", permission_level="Read")])).insert()
    page = frappe.get_doc(dict(doctype="Wiki Document", title="Synthetic CI Specification",
                               parent_wiki_document=space.root_group, content=approved, is_published=0)).insert()
    frappe.set_user(author)
    doc = frappe.get_doc(dict(doctype="PI Controlled Document", document_id=spec_id,
                              document_title="Synthetic CI Specification", category="Business Source of Truth",
                              version=1, status="Draft", document_owner=author, approver=approver,
                              access_class="Internal", effective_date=today(), source_reference="CI-FIXTURE",
                              change_summary="Synthetic test only", wiki_page_ref=page.name)).insert()
    doc.status = "Under Review"
    doc.save()
    frappe.set_user(approver)
    doc.reload()
    doc.approval_evidence_ref = "CI-APPROVAL"
    doc.status = "Approved"
    doc.save()
    ensure(doc.content_sha256 == content_digest(approved), "Approval checksum")
    doc.status = "Published"
    doc.save()
    snapshot_name = doc.approved_snapshot
    frappe.set_user("Administrator")
    # Editing the working Wiki page must not affect the authoritative approved bytes.
    page.reload()
    page.content = "# Unapproved working edit"
    page.save()
    flag = frappe.get_doc("PI Feature Flag", "specifications.read")
    ensure(not flag.enabled, "Specification flag defaults off")
    frappe.conf["proinspect_spec_reader_scopes"] = {reader: [spec_id]}
    frappe.set_user(reader)
    denied(lambda: specification(spec_id))
    frappe.set_user("Administrator")
    flag.enabled = 1
    flag.save()
    try:
        frappe.set_user(reader)
        denied(lambda: frappe.get_doc("PI Specification Snapshot", snapshot_name).check_permission("read"))
        denied(lambda: specification("PI-01-9998"))
        frappe.local.response_headers = {}
        ensure(specification(spec_id)["data"]["markdown"] == approved, "Frozen published bytes")
        ensure(frappe.local.response_headers.get("Cache-Control") == "no-store", "No shared cache")
        frappe.set_user("Guest")
        denied(lambda: specification(spec_id))
    finally:
        frappe.set_user("Administrator")
        frappe.conf.pop("proinspect_spec_reader_scopes", None)
        flag.reload()
        flag.enabled = 0
        flag.save()
    frappe.db.commit()
    print("SPECIFICATION_ACCEPTANCE: approved content, scoped retrieval, denial and disabled default")
