import sys
from pathlib import Path
import ast

bench = Path(sys.argv[1]) if len(sys.argv) == 2 else Path("/home/frappe/frappe-bench")

path = bench / "apps/helpdesk/helpdesk/setup/install.py"

if not path.is_file():
    raise SystemExit("ERROR: Helpdesk installation source not found")

source = path.read_text()

marker = "def get_custom_fields():"
patched_marker = "def _proinspect_original_get_custom_fields():"

replacement = '''def get_custom_fields():
    """Reuse the standard Framework Tag.color field when compatible."""

    fields = _proinspect_original_get_custom_fields()

    standard = frappe.db.get_value(
        "DocField",
        {"parent": "Tag", "fieldname": "color"},
        ["fieldtype", "options"],
        as_dict=True,
    )

    if not standard:
        return fields

    candidates = [
        field for field in fields.get("Tag", [])
        if field.get("fieldname") == "color"
    ]

    if not candidates:
        frappe.throw("Missing Helpdesk Tag.color definition")

    if len(candidates) != 1:
        frappe.throw("Unexpected Helpdesk Tag.color definitions")

    expected = candidates[0]

    expected_options = {
        value.strip()
        for value in (expected.get("options") or "").splitlines()
        if value.strip()
    }

    standard_options = {
        value.strip()
        for value in (standard.options or "").splitlines()
        if value.strip()
    }

    if (
        standard.fieldtype != expected.get("fieldtype")
        or not expected_options.issubset(standard_options)
    ):
        frappe.throw(
            "Existing standard Tag.color field is incompatible "
            "with Helpdesk"
        )

    if frappe.db.exists(
        "Custom Field",
        {"dt": "Tag", "fieldname": "color"}
    ):
        frappe.throw(
            "Both standard and custom Tag.color fields exist. "
            "Metadata review required."
        )

    fields["Tag"] = [
        field for field in fields["Tag"]
        if field.get("fieldname") != "color"
    ]

    return fields


def _proinspect_original_get_custom_fields():'''

ast.parse(source)
original = source.replace(replacement, marker)
if original.count('"fieldname": "color"') != 1 or original.count(marker) != 1:
    raise SystemExit("Unexpected Helpdesk Tag.color source; review upstream")
if patched_marker in source:
    if source.count(patched_marker) != 1 or replacement not in source:
        raise SystemExit("Incomplete Tag.color patch")
    raise SystemExit(0)

updated = source.replace(marker, replacement, 1)

ast.parse(updated)

path.write_text(updated)

print("SUCCESS: Helpdesk Tag.color compatibility patch applied")
