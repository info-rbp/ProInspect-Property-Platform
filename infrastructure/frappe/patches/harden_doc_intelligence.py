"""Phase 1 installation-only safety patch for Doc Intelligence 1.0.0.

No document processing, provider calls, uploads or generated business transactions
are approved. Allow only explicitly enabled owner-scoped reads; all other RPCs,
record writes and network entry points fail closed. Changing this requires a new
security review and new pinned source. Validate exact upstream input hashes and
idempotence; never silently patch a different revision.
"""
from __future__ import annotations

import ast
import hashlib
import json
from pathlib import Path
import sys

PREFIX = "doc_intelligence/doc_intelligence/"
FILES = {
    PREFIX + "api/__init__.py": "1d326cf963d336d16f2976edebcebb0a922a1a3fb28a8792a42425baa6718f87",
    PREFIX + "doctype/ai_document/ai_document.py": "6dc2c88158d87200f2ce3a27b8484e34ecbe88a43f1667bccc76f425ce24a0ba",
    PREFIX + "doctype/ai_document/ai_document.json": "3192577d87be051041f77b58d10ca20c0789676f9e5da4c40c2d396eb1ba496f",
    PREFIX + "llm_engine.py": "acee8a8e82b7c470ef69a39b5f595c007bfcb6f76d1750c40fe015f2e5450768",
}
MARKER = "# PROINSPECT PHASE1 SECURITY PATCH: READ-ONLY"
DENY = 'frappe.throw("Doc Intelligence operation is disabled pending security approval.", frappe.PermissionError)'


def digest(data):
    return hashlib.sha256(data).hexdigest()


def _decorator_named(node, name):
    node = node.func if isinstance(node, ast.Call) else node
    return isinstance(node, ast.Attribute) and node.attr == name


def replace_body(source, targets):
    """Replace bodies while keeping existing signatures/decorators and docstrings."""
    lines = source.splitlines(keepends=True)
    edits = []
    matched = set()
    for node in ast.walk(ast.parse(source)):
        if not isinstance(node, ast.FunctionDef) or node.name not in targets:
            continue
        matched.add(node.name)
        first = node.body[0]
        start = first.lineno - 1
        if (isinstance(first, ast.Expr) and isinstance(first.value, ast.Constant)
                and isinstance(first.value.value, str) and len(node.body) > 1):
            start = node.body[1].lineno - 1
        indent = ' ' * (node.col_offset + 4)
        # Upstream functions in this pinned revision are space-indented.
        edits.append((start, node.end_lineno, ''.join(indent + line + '\n' for line in targets[node.name].splitlines())))
    if matched != set(targets):
        raise ValueError("Unexpected function inventory during Doc Intelligence patch")
    for start, end, body in sorted(edits, reverse=True):
        lines[start:end] = [body]
    return ''.join(lines)


def patch_api(source):
    endpoints = {n.name for n in ast.parse(source).body if isinstance(n, ast.FunctionDef)
                 and any(_decorator_named(d, 'whitelist') for d in n.decorator_list)}
    required = {'list_documents','get_document','get_document_stats','upload_document','ask_document','compare_documents','create_purchase_invoice','create_purchase_invoice_doc','create_entity_doc','create_entities_bulk','create_transaction_doc','copilot_confirm_create','get_csrf_token'}
    if not required <= endpoints:
        raise ValueError("Unexpected Doc Intelligence endpoints")
    bodies = dict.fromkeys(endpoints, DENY)
    bodies.update({
        'check_app_permission': 'return (frappe.session.user != "Guest" and "Doc Intelligence User" in frappe.get_roles() and frappe.conf.get("proinspect_doc_intelligence_read_enabled") is True)',
        'get_document': '''if not check_app_permission():
    frappe.throw("Document unavailable.", frappe.PermissionError)
if not frappe.db.exists("AI Document", {"name": doc_name, "owner": frappe.session.user}):
    frappe.throw("Document unavailable.", frappe.PermissionError)
doc = frappe.get_doc("AI Document", doc_name)
if doc.owner != frappe.session.user:
    frappe.throw("Document unavailable.", frappe.PermissionError)
doc.check_permission("read")
return doc.as_dict()''',
        'list_documents': '''if not check_app_permission():
    frappe.throw("Document unavailable.", frappe.PermissionError)
filters = {"owner": frappe.session.user}
if status:
    filters["status"] = status
if document_type:
    filters["document_type"] = document_type
if search:
    filters["title"] = ["like", "%" + str(search) + "%"]
rows = frappe.get_list("AI Document", filters=filters, fields=["name","title","document_type","status","owner"], order_by="creation desc", limit_page_length=min(100,max(1,cint(limit))), limit_start=max(0,cint(offset)))
return {"data": rows, "total": frappe.db.count("AI Document", filters=filters)}''',
        'get_document_stats': '''if not check_app_permission():
    frappe.throw("Document unavailable.", frappe.PermissionError)
owner = frappe.session.user
counts = {state.lower(): frappe.db.count("AI Document", {"owner": owner, "status": state}) for state in ("Ready", "Processing", "Failed", "Pending")}
counts["total"] = frappe.db.count("AI Document", {"owner": owner})
return counts''',
    })
    # Disable non-whitelisted helper that bypasses item permissions as well.
    bodies['_create_item'] = DENY
    return replace_body(source, bodies)


def patch_controller(source):
    targets = dict.fromkeys(('before_save','after_insert','on_update','process_document','extract_text'), DENY)
    targets['fail_stuck_processing_documents'] = 'return None  # No processing is scheduled in Phase 1.'
    return replace_body(source, targets)


def patch_provider(source):
    names = ('_http_openai_compat','list_provider_models','_call_openai_compat','_call_openai_compat_model','_call_claude','llm_call','analyse_document','ask_question','compare_documents','_vision_call_openai_compat','_vision_call_claude','vision_extract_text','_vision_call_gemini_native')
    # Import locally to ensure no upstream import assumptions.
    return replace_body(source, {name: 'import frappe\n' + DENY for name in names})


def patch_permissions(source):
    doc = json.loads(source)
    doc['permissions'] = [{'role':'System Manager','read':1}, {'role':'Doc Intelligence User','read':1,'if_owner':1}]
    return json.dumps(doc, indent=2) + '\n'


TRANSFORMS = dict(zip(FILES, (patch_api, patch_controller, patch_permissions, patch_provider), strict=True))


def expected_outputs(root):
    # Pristine source only, exact selected upstream line endings/content.
    outputs = {}
    for name, expected in FILES.items():
        data = (root / name).read_bytes()
        if digest(data) != expected:
            raise ValueError('Unexpected pristine Doc Intelligence source: ' + name)
        patched = TRANSFORMS[name](data.decode())
        if name.endswith('.py'):
            patched = MARKER + '\n' + patched
            ast.parse(patched)
        outputs[name] = patched.encode()
    return outputs


def apply(root):
    states = {name: digest((root / name).read_bytes()) for name in FILES}
    if states == PATCHED_HASHES:
        remove_bundled_dumps(root)
        return
    if states != FILES:
        raise ValueError('Unexpected or partial Doc Intelligence patch; stop build')
    outputs = expected_outputs(root)
    if {name: digest(data) for name, data in outputs.items()} != PATCHED_HASHES:
        raise ValueError('Patch output differs from reviewed hashes')
    for name, data in outputs.items():
        (root / name).write_bytes(data)
    remove_bundled_dumps(root)


def remove_bundled_dumps(root):
    # Two Redis dump files were tracked upstream. Never inspect, distribute or restore them.
    for name in ("frontend/dump.rdb", "doc_intelligence/doc_intelligence/page/di_copilot/dump.rdb"):
        (root / name).unlink(missing_ok=True)
    if any(root.rglob("*.rdb")):
        raise ValueError("Unexpected Redis dump in Doc Intelligence source")


PATCHED_HASHES = {'doc_intelligence/doc_intelligence/api/__init__.py': 'a6204d29c708b4c120cc99c63f53f6abcc0e5ff3c6f7ff19f01aebd3c91cc476',
 'doc_intelligence/doc_intelligence/doctype/ai_document/ai_document.py': '1714d85cc7bc401952bd47d86a1563cf8c2bce9408f470eb8f1bf49ff70ce8bc',
 'doc_intelligence/doc_intelligence/doctype/ai_document/ai_document.json': '613ab13be6132ade9ba18aef6e83ea53aed419e3dba81cd44e1dd1b9628a5fbc',
 'doc_intelligence/doc_intelligence/llm_engine.py': 'df32f37af01f44d336f362bea03762efa94bfae567f82da179632cdc3a7eca73'}

if __name__ == '__main__':
    bench = Path(sys.argv[1]) if len(sys.argv) == 2 else Path('/home/frappe/frappe-bench')
    apply(bench / 'apps/doc_intelligence')
    print('Doc Intelligence exact pinned source patched; writes and providers disabled')
